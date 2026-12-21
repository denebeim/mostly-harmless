#!/usr/bin/env python3
"""Generate isolated gethomepage configurations from the pinned site model."""
import argparse
import ipaddress
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROLES = {"public": 3070, "household": 3071, "admin": 3072}
ART = ("01-gentlemens-club", "02-minimalist-lounge-labeled-mug",
       "03-brutalist-vault", "04-organic-greenhouse-labeled-mug",
       "06-joy-on-her-best-day-v2", "scroll")


def label(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", value):
        raise ValueError("Invalid DNS label")
    return value


def load_site(root):
    # The repo's existing Git guard is the authoritative pin check.
    sys.path.insert(0, str(root / "scripts"))
    from check_private_checkout import check, git
    from check_site_hosts import validate, validate_domains
    check(root)

    def read(path):
        source = root / "pii" / path
        if source.resolve() != source:
            raise ValueError("Private input must be a regular pinned file")
        data = source.read_text()
        if data.rstrip("\n") != git(root / "pii", "show", f"HEAD:{path}"):
            raise ValueError("Private input differs from committed content")
        return data

    domains = read("network/domains.json")
    hosts = read("network/hosts.csv")
    validate_domains(domains)
    validate(hosts)
    return json.loads(domains), {row.split(",")[0].lower() for row in hosts.splitlines()[1:]}, json.loads(read("homepage/catalog.json"))


def valid_url(raw, local):
    if not isinstance(raw, str):
        raise ValueError("Invalid external target")
    u = urlsplit(raw)
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment:
        raise ValueError("External target must be HTTPS without credentials, query or fragment")
    hostname = u.hostname.rstrip(".").lower()
    if hostname == local or hostname.endswith("." + local) or "." not in hostname:
        raise ValueError("External target cannot name a native local host")
    try:
        ipaddress.ip_address(hostname)
    except ValueError:
        return raw
    raise ValueError("Use a DNS name, not a literal IP address")


def resolve_catalog(domains, hosts, catalog):
    parent = domains["site_parent_domain"]
    local = label(domains["site_local_label"]) + "." + parent
    if not isinstance(catalog, dict) or set(catalog) != {"staging", "services", *ROLES}:
        raise ValueError("Invalid Homepage catalog keys")
    if set(catalog["staging"]) != set(ROLES):
        raise ValueError("Missing staging role")
    stage = {r: label(n) + "." + local for r, n in catalog["staging"].items()}
    if len(set(stage.values())) != len(ROLES):
        raise ValueError("Staging origins must be distinct")
    services = {}
    for key, spec in catalog["services"].items():
        label(key)
        if not isinstance(spec, dict) or set(spec) - {"label", "namespace", "port"} or not {"label", "namespace"} <= set(spec):
            raise ValueError("Invalid service origin")
        name, namespace = label(spec["label"]), spec["namespace"]
        if namespace not in ("parent", "local"):
            raise ValueError("Invalid service namespace")
        if namespace == "local" and name not in hosts:
            raise ValueError("Local service must reference a canonical managed host")
        port = spec.get("port")
        if port is not None and (type(port) is not int or not 1 <= port <= 65535):
            raise ValueError("Invalid service port")
        origin = "https://" + name + "." + (local if namespace == "local" else parent)
        if port is not None:
            origin += f":{port}"
        services[key] = (origin, namespace)

    def target(spec, role, themed):
        if type(themed) is not bool or not isinstance(spec, dict):
            raise ValueError("Invalid target")
        if set(spec) == {"external_url"}:
            if themed:
                raise ValueError("Only explicit site service entries may carry a theme")
            return valid_url(spec["external_url"], local)
        if set(spec) - {"service", "path"} or spec.get("service") not in services:
            raise ValueError("Target must reference a declared service")
        origin, namespace = services[spec["service"]]
        if namespace == "local" and (role == "public" or themed):
            raise ValueError("Native local service cannot be public or themed")
        path = spec.get("path", "/")
        if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or any(c in path for c in ("?", "#", "\\", "\r", "\n")):
            raise ValueError("Invalid route path")
        return origin + path

    def entry(item, role):
        if not isinstance(item, dict) or set(item) - {"name","group","description","icon","target","themed","tabs"}:
            raise ValueError("Unknown service field")
        if not all(isinstance(item.get(k), str) and item[k].strip() for k in ("name","group")) or "target" not in item:
            raise ValueError("Service requires name, group and target")
        result = {k:v for k,v in item.items() if k not in ("target","tabs")}
        result["href"] = target(item["target"], role, item.get("themed", False))
        if role == "public" and (item.get("themed") or item.get("tabs")):
            raise ValueError("Public catalog cannot contain themed or related interface entries")
        tabs = []
        for t in item.get("tabs", []):
            if not isinstance(t, dict) or set(t) - {"label","target","themed"} or not isinstance(t.get("label"), str) or "target" not in t:
                raise ValueError("Invalid related interface")
            tabs.append({"label":t["label"], "href":target(t["target"], role, t.get("themed",False)), "themed":t.get("themed",False)})
        if tabs:
            result["tabs"] = tabs
        return result

    routes = {}
    for role in ROLES:
        if not isinstance(catalog[role], list):
            raise ValueError("Role catalog must be a list")
        routes[role] = [entry(item, role) for item in catalog[role]]
        names = [item["name"] for item in routes[role]]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate service name in role")
    household_names = {item["name"] for item in routes["household"]}
    routes["household"] = [x for x in routes["public"] if x["name"] not in household_names] + routes["household"]
    return routes, stage


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def build(a, model):
    if not re.fullmatch(r"ghcr\.io/gethomepage/homepage(?::[^@]+)?@sha256:[0-9a-f]{64}", a.image):
        raise ValueError("Use controller-verified Homepage image digest")
    routes, stage = resolve_catalog(*model)
    artwork = a.artwork.resolve()
    if any(not (artwork / f"{img}.webp").is_file() for img in ART):
        raise ValueError("Missing artwork")
    output = a.output.resolve()
    if output == REPO or REPO in output.parents:
        raise ValueError("Generated site configuration must remain outside the public checkout")
    output.mkdir(parents=True, exist_ok=False, mode=0o700)
    external = {r: "https://" + stage[r] if a.lan_stage else f"http://127.0.0.1:{p}" for r,p in ROLES.items()}
    for role, port in ROLES.items():
        root = output / role
        config, images = root / "config", root / "images"
        config.mkdir(parents=True)
        images.mkdir()
        for image in ART:
            shutil.copyfile(artwork / f"{image}.webp", images / f"{image}.webp")
        groups, theme_links, sublinks = {}, [], {}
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
        for name, value in (("widgets",[]),("bookmarks",[]),("docker",{}),("kubernetes",{})):
            write_json(config / f"{name}.yaml", value)
        shutil.copyfile(HERE / "custom.css", config / "custom.css")
        manifest = {"view":role, "themedLinks":theme_links, "tabs":sublinks,
                    "signin":external["household"] + "/" if role == "public" else None}
        (config / "custom.js").write_text("window.deepthotConfig = "+json.dumps(manifest, ensure_ascii=False)+";\n"+(HERE / "custom.js").read_text())
        allowed = f"127.0.0.1:{port},localhost:{port}"
        if a.lan_stage:
            allowed += "," + stage[role]
        env = {"HOMEPAGE_ALLOWED_HOSTS":allowed, "HOMEPAGE_AUTH_ENABLED":"false" if role == "public" else "true"}
        service = {"image":a.image,"ports":[f"127.0.0.1:{port}:3000"],
                   "volumes":["./config:/app/config","./images:/app/public/images/deepthot:ro"],
                   "environment":env, "restart":"no"}
        if role != "public":
            env["HOMEPAGE_OIDC_AUTO_LOGIN"]="true"
            service["env_file"]=["./oidc.env"]
            (root / "oidc.env.example").write_text("HOMEPAGE_AUTH_SECRET=\nHOMEPAGE_OIDC_ISSUER=\n"
                "HOMEPAGE_OIDC_CLIENT_ID=\nHOMEPAGE_OIDC_CLIENT_SECRET=\n"
                f"HOMEPAGE_EXTERNAL_URL={external[role]}\n")
        write_json(root / "compose.yaml", {"services":{"homepage":service}})
    # Operator-only output, outside the checkout; not mounted into public Homepage.
    if a.lan_stage:
        write_json(output / "staging-origins.json", {r:{"origin":external[r],"port":p} for r,p in ROLES.items()})
    print("Generated isolated Homepage candidates; nothing deployed.")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--image", required=True)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--artwork", type=Path, default=HERE.parent / "www" / "images")
    p.add_argument("--lan-stage", action="store_true", help="Derive LAN staging vhosts; no DNS or proxy changes")
    args = p.parse_args()
    try:
        build(args, load_site(REPO))
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, ImportError):
        p.exit(1, "Invalid/missing pinned private inputs or candidate prerequisites; nothing deployed.\n")


if __name__ == "__main__":
    main()
