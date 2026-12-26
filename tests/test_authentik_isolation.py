import unittest
from pathlib import Path

import yaml
from jinja2 import Environment, StrictUndefined

ROLE = Path(__file__).resolve().parents[1] / "roles/authentik"


class IsolationTest(unittest.TestCase):
    def setUp(self):
        self.env = Environment(undefined=StrictUndefined)
        self.defaults = yaml.safe_load((ROLE / "defaults/main.yaml").read_text())
        source = (ROLE / "tasks/main.yaml").read_text()
        self.tasks = yaml.safe_load(source.replace("!unsafe ", ""))
        self.filters = [line.strip()[2:] for line in source.splitlines()
                        if line.strip().startswith("- label=com.docker.compose.project=")]

    def test_project_selection(self):
        compose = next(t["community.docker.docker_compose_v2"] for t in self.tasks
                       if "community.docker.docker_compose_v2" in t)
        self.assertEqual(self.defaults["authentik_project_name"], "authentik")
        for name in ("authentik", "authentik-next"):
            context = dict(authentik_project_name=name)
            for key in ("authentik_project_dir", "authentik_data_dir"):
                context[key] = self.env.from_string(self.defaults[key]).render(context)
            self.assertEqual(context["authentik_data_dir"], f"/home/{name}/data")
            self.assertEqual(self.env.from_string(compose["project_name"]).render(context), name)
            self.assertEqual([self.env.from_string(f).render(context) for f in self.filters],
                             [f"label=com.docker.compose.project={name}"] * 2)
            guard = next(t for t in self.tasks if t["name"].startswith("Keep replacement"))
            check = self.env.compile_expression(guard["ansible.builtin.assert"]["that"][-1])
            self.assertTrue(check(**context))
            if name == "authentik-next":
                context["authentik_data_dir"] = "/home/authentik/data"
                self.assertFalse(check(**context))

    def test_volume_guards(self):
        fresh = next(t for t in self.tasks if t["name"].startswith("Keep retained"))
        adoption = next(t["block"] for t in self.tasks if "block" in t and
                        any("Preserve the running" in item["name"] for item in t["block"]))
        live = next(t for t in adoption if t["name"].startswith("Preserve the running"))
        for task, key, expected in [(fresh, "authentik_docker_volumes", True),
                                    (live, "authentik_live_postgres", False)]:
            check = self.env.compile_expression(task["ansible.builtin.assert"]["that"][-1])
            for volume, result in [("authentik_database", expected),
                                   ("authentik-next_database", not expected)]:
                values = {key: {"stdout_lines": ["postgres", volume]}}
                self.assertEqual(check(authentik_project_name="authentik-next", **values), result)
