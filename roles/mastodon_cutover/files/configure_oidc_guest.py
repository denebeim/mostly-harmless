"""Receive private OIDC configuration via SSH stdin; never print credentials."""
import json,os,re,subprocess,sys,tempfile,time
from pathlib import Path
cfg=json.load(sys.stdin)
assert subprocess.check_output(["hostname","-f"],text=True).strip()==cfg["guest_hostname"]
path=Path("/home/mastodon/.env.production")
assert path.is_file() and not path.is_symlink()
text=path.read_text()
assert re.search(r"(?m)^LOCAL_DOMAIN="+re.escape(cfg["domain"])+r"$",text)
st=path.stat()
subject=cfg["subject"]
assert re.fullmatch(r"[a-fA-F0-9-]{36}",subject)
# Explicitly bind the IdP's stable UUID to the already-existing local owner.
# Refuse any conflicting existing identity instead of reattaching by email.
ruby = (
    "u=Account.find_local("+json.dumps(cfg["username"])+").user;"
    "raise 'Expected local Owner' unless u.role.name=='Owner' && u.account.domain.nil?;"
    "raise 'Actor mismatch' unless u.account.id.to_s=="+json.dumps(cfg["actor_id"])+";"
    "uid="+json.dumps(subject)+";p='openid_connect';"
    "i=Identity.find_by(provider:p,uid:uid);"
    "raise 'Subject already bound elsewhere' if i && i.user_id!=u.id;"
    "raise 'Other OIDC identity exists' if Identity.where(provider:p,user_id:u.id).where.not(uid:uid).exists?;"
    "Identity.create!(provider:p,uid:uid,user:u) unless i;"
    "puts 'identity-bound'"
)
r=subprocess.run(["docker","compose","exec","-T","web","bundle","exec","rails","runner",ruby],
                 cwd=path.parent,capture_output=True,text=True,timeout=90)
assert r.returncode==0 and "identity-bound" in r.stdout,"Scoped identity binding failed"
values={
    "OIDC_ENABLED":"true",
    "OIDC_DISPLAY_NAME":"Authentik",
    "OIDC_DISCOVERY":"true",
    "OIDC_ISSUER":cfg["issuer"],
    "OIDC_SCOPE":"openid,profile,email",
    "OIDC_UID_FIELD":"sub",
    "OIDC_CLIENT_ID":cfg["client_id"],
    "OIDC_CLIENT_SECRET":cfg["client_secret"],
    "OIDC_REDIRECT_URI":"https://"+cfg["domain"]+"/auth/auth/openid_connect/callback",
    "OIDC_USE_PKCE":"true",
    "OIDC_SECURITY_ASSUME_EMAIL_IS_VERIFIED":"false",
    "ALLOW_UNSAFE_AUTH_PROVIDER_REATTACH":"false",
    "OMNIAUTH_ONLY":"false",
}
for k,v in values.items():
    assert re.fullmatch(r"[A-Za-z0-9_.,:/-]+",v), "Unexpected OIDC configuration value"
existing={k:re.findall(r"(?m)^"+re.escape(k)+r"=(.*)$",text) for k in values}
assert all(not prior or prior==[values[k]] for k,prior in existing.items()),"Unexpected existing OIDC configuration"
missing=[f"{k}={v}" for k,v in values.items() if not existing[k]]
if missing:
    recovery=Path("/root/mastodon-oidc-recovery")
    recovery.mkdir(mode=0o700,exist_ok=True)
    assert recovery.is_dir() and not recovery.is_symlink() and recovery.stat().st_mode&0o777==0o700
    backup=recovery/(path.name+"."+str(time.time_ns()))
    fd=os.open(backup,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,"w") as f:f.write(text);f.flush();os.fsync(f.fileno())
    def install(content):
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,mode="w") as f:
            f.write(content);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),0o600);os.fchown(f.fileno(),st.st_uid,st.st_gid)
        os.replace(f.name,path)
    def restart():
        subprocess.run(["docker","compose","up","-d","--no-deps","--wait","--wait-timeout","180",
                        "web","streaming","sidekiq"],cwd=path.parent,check=True,
                        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=210)
    try:
        install(text.rstrip("\n")+"\n"+"\n".join(missing)+"\n")
        restart()
    except Exception:
        install(text);restart();raise
    print("changed OIDC config; verified original actor binding")
else:
    print("unchanged OIDC config; verified original actor binding")
