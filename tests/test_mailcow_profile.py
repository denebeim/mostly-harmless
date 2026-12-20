from pathlib import Path
import unittest
import yaml


REPO_ROOT = Path(__file__).resolve().parent.parent


class MailcowProfileTests(unittest.TestCase):
    def test_playbook_and_defaults_exist(self):
        playbook = yaml.safe_load((REPO_ROOT / "mailcow.yaml").read_text())
        self.assertEqual(len(playbook), 2)
        self.assertEqual(playbook[0]["ansible.builtin.import_playbook"], "vm.yaml")
        self.assertEqual(playbook[0]["vars"]["vm"]["id"], "{{ mailcow_vm_id | default(206) | int }}")
        self.assertEqual(playbook[1]["hosts"], "{{ mailcow_host | default('mailcow') }}")
        self.assertEqual(playbook[1]["roles"][0]["role"], "mailcow")

        defaults = yaml.safe_load(
            (REPO_ROOT / "roles" / "mailcow" / "defaults" / "main.yaml").read_text()
        )
        self.assertEqual(defaults["mailcow_hostname"], "mail.{{ mailcow_domain }}")
        self.assertEqual(defaults["mailcow_recipient_delimiter"], "+-")
        self.assertEqual(defaults["mailcow_nat_ports"], [25, 587, 465, 143, 993])
        self.assertIn("auth.{{ mailcow_domain }}", defaults["mailcow_oidc_extra_hosts"][0])

    def test_install_tasks_include_subaddressing_and_oidc_override(self):
        install_tasks = (
            REPO_ROOT / "roles" / "mailcow" / "tasks" / "install.yaml"
        ).read_text()
        self.assertIn("data/conf/postfix/extra.cf", install_tasks)
        self.assertIn("data/conf/dovecot/extra.conf", install_tasks)
        self.assertIn("docker-compose.override.yml", install_tasks)

        override_tpl = (
            REPO_ROOT / "roles" / "mailcow" / "templates" / "docker-compose.override.yml.j2"
        ).read_text()
        self.assertIn("php-fpm-mailcow:", override_tpl)
        self.assertIn("extra_hosts:", override_tpl)

    def test_user_guide_and_www_link(self):
        guide = (REPO_ROOT / "docs" / "mailcow-user-setup.md").read_text()
        self.assertIn("https://mail.deepthot.org/SOGo", guide)
        self.assertIn("https://mail.deepthot.org/user", guide)
        self.assertIn("993", guide)
        self.assertIn("465", guide)
        self.assertIn("587", guide)

        www_index = (REPO_ROOT / "ai-twiddles" / "www" / "index.html").read_text()
        self.assertIn("https://mail.deepthot.org/SOGo", www_index)
        self.assertIn("mail-setup.html", www_index)

        www_guide = (REPO_ROOT / "ai-twiddles" / "www" / "mail-setup.html").read_text()
        self.assertIn("993", www_guide)
        self.assertIn("465", www_guide)
        self.assertIn("587", www_guide)
        self.assertIn("+shopping@", www_guide)

    def test_local_dns_uses_kea_ddns_key(self):
        local_dns = (
            REPO_ROOT / "roles" / "mailcow" / "tasks" / "local_dns.yaml"
        ).read_text()
        self.assertNotIn("nsupdate -l", local_dns)
        self.assertIn("kea-ddns-key", local_dns)
        self.assertIn("mailcow_service_cnames", local_dns)

    def test_service_cnames_and_tls_sans(self):
        defaults = yaml.safe_load(
            (REPO_ROOT / "roles" / "mailcow" / "defaults" / "main.yaml").read_text()
        )
        self.assertEqual(defaults["mailcow_service_cnames"], ["smtp", "imap"])
        cf_tasks = (
            REPO_ROOT / "roles" / "mailcow" / "tasks" / "cloudflare.yaml"
        ).read_text()
        self.assertIn("mailcow_service_cnames", cf_tasks)
        tls_tasks = (
            REPO_ROOT / "roles" / "mailcow" / "tasks" / "tls.yaml"
        ).read_text()
        self.assertIn("--expand", tls_tasks)
        self.assertIn("mailcow_cert_domains", tls_tasks)


if __name__ == "__main__":
    unittest.main()
