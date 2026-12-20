#!/usr/bin/env python3
"""Generate isolated, genuine gethomepage/Homepage instances.

Input routes are supplied only after the controller verifies them. This tool
does not deploy, update DNS, configure Authentik or modify existing Homepage.
"""
import argparse
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROLES = {"public": 3070, "household": 3071, "admin": 3072}
ART = ("01-gentlemens-club", "02-minimalist-lounge-labeled-mug",
       "03-brutalist-vault", "04-organic-greenhouse-labeled-mug",
       "06-joy-on-her-best-day-v2", "scroll")
PUBLIC = [
    {"group":"Stories & sharing","name":"DeepThot Stuff","description":"Joy's stories and experiments","href":"https://deepthotstuff.blogspot.com/","icon":"mdi-book-open-variant"},
    {"group":"Projects","name":"Mostly Harmless","description":"How Deepthot is built","href":"https://github.com/denebeim/mostly-harmless","icon":"github.png"},
]
# Used only for the candidate's loopback destinations. Production routing is a
# separate gate; the same roles never share config directories or OIDC clients.
def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")

def valid_url(raw):
    if not isinstance(raw, str):
        raise ValueError("href must be an HTTPS URL")
    u = urlsplit(raw)
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise ValueError(f"Use an HTTPS URL without credentials: {raw!r}")
    if u.query or u.fragment:
        raise ValueError("Route inputs cannot contain query parameters or fragments")
    return raw

def routes_for(role, extra):
    result = [dict(x) for x in PUBLIC] if role != "admin" else []
    if role != "public":
        for x in extra.get(role, []):
            if not isinstance(x, dict) or not all(isinstance(x.get(k), str) and x[k].strip() for k in ("name","group","href")):
                raise ValueError("Every private route needs name, group and href")
            if set(x) - {"name","group","href","description","icon","themed","tabs"}:
                raise ValueError("Unknown route field; credentials do not belong here")
            x = dict(x)
            valid_url(x["href"])
            if x.get("themed") and urlsplit(x["href"]).hostname.endswith(".local.deepthot.org"):
                raise ValueError("Never apply a theme to a native .local origin")
            for t in x.get("tabs", []):
                if not {"label","href"} <= set(t) or set(t) - {"label","href","themed"}:
                    raise ValueError("Tabs need label and href, with an optional themed flag")
                valid_url(t["href"])
                if t.get("themed") and urlsplit(t["href"]).hostname.endswith(".local.deepthot.org"):
                    raise ValueError("Never apply a theme to a native .local origin")
            # Override a public tile only within this private instance.
            result = [r for r in result if r["name"] != x["name"]]
            result.append(x)
    return result

def build(a):
    if not re.fullmatch(r"ghcr\.io/gethomepage/homepage(?::[^@]+)?@sha256:[0-9a-f]{64}", a.image):
        raise ValueError("Use the controller-verified gethomepage image digest; no latest tag")
    extra = json.loads(a.routes.read_text()) if a.routes else {}
    if not isinstance(extra, dict) or set(extra) - {"household","admin"}:
        raise ValueError("Only household and admin route maps are accepted")
    routes = {role: routes_for(role, extra) for role in ROLES}
    artwork = a.artwork.resolve()
    for image in ART:
        if not (artwork / f"{image}.webp").is_file():
            raise FileNotFoundError(f"{image}.webp missing")
    a.output.mkdir(parents=True, exist_ok=False)
    for role, port in ROLES.items():
        root = a.output / role
        config = root / "config"
        images = root / "images"
        config.mkdir(parents=True)
        images.mkdir()
        for image in ART:
            shutil.copyfile(artwork / f"{image}.webp", images / f"{image}.webp")
        groups = {}
        theme_links = []
        sublinks = {}
        for i, item in enumerate(routes[role]):
            service_id = f"dt-service-{i}"
            entry = {"id":service_id, "href":item["href"], "description":item.get("description","")}
            if item.get("icon"):
                entry["icon"] = item["icon"]
            groups.setdefault(item["group"], []).append({item["name"]:entry})
            if item.get("themed"):
                theme_links.append(item["href"])
            if item.get("tabs"):
                sublinks[service_id] = item["tabs"]
                theme_links.extend(t["href"] for t in item["tabs"] if t.get("themed"))
        write_json(config / "services.yaml", [{k:v} for k,v in groups.items()])
        write_json(config / "settings.yaml", {"title":"Deepthot","theme":"dark","color":"slate",
                   "layout":{k:{"style":"column"} for k in groups}, "showStats":False,
                   "disableUpdateCheck":True,"hideVersion":True})
        write_json(config / "widgets.yaml", [])
        write_json(config / "bookmarks.yaml", [])
        write_json(config / "docker.yaml", {})
        write_json(config / "kubernetes.yaml", {})
        shutil.copyfile(HERE / "custom.css", config / "custom.css")
        manifest = {"view":role, "themedLinks":theme_links, "tabs":sublinks,
                    "signin": "http://127.0.0.1:3071/" if role == "public" else None}
        (config / "custom.js").write_text("window.deepthotConfig = "+json.dumps(manifest, ensure_ascii=False)+";\n"+(HERE / "custom.js").read_text())
        env = {"HOMEPAGE_ALLOWED_HOSTS": f"127.0.0.1:{port},localhost:{port}",
               "HOMEPAGE_AUTH_ENABLED":"false" if role == "public" else "true"}
        service = {"image":a.image,"ports":[f"127.0.0.1:{port}:3000"],
                   "volumes":["./config:/app/config","./images:/app/public/images/deepthot:ro"],
                   "environment":env, "restart":"no"}
        if role != "public":
            env["HOMEPAGE_OIDC_AUTO_LOGIN"]="true"
            # An independently provisioned Authentik application per audience.
            # No secrets are generated, copied, or embedded by this tool.
            service["env_file"]=["./oidc.env"]
            (root / "oidc.env.example").write_text(
                "HOMEPAGE_AUTH_SECRET=\nHOMEPAGE_OIDC_ISSUER=\n"
                "HOMEPAGE_OIDC_CLIENT_ID=\nHOMEPAGE_OIDC_CLIENT_SECRET=\n"
                f"HOMEPAGE_EXTERNAL_URL=http://127.0.0.1:{port}\n")
        write_json(root / "compose.yaml", {"services":{"homepage":service}})
    print(f"Generated isolated Homepage candidates in {a.output}; nothing deployed.")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--image", required=True)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--artwork", type=Path, default=HERE.parent / "www" / "images")
    p.add_argument("--routes", type=Path, help="Verified private links JSON; no secrets")
    a = p.parse_args()
    build(a)

if __name__ == "__main__":
    main()
