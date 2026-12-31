"""Run only in the verified Authentik Django shell for Mastodon root OIDC."""
import json
import secrets
from django.db import transaction
from authentik.core.models import Application, User
from authentik.crypto.models import CertificateKeyPair
from authentik.flows.models import Flow
from authentik.policies.models import PolicyBinding
from authentik.providers.oauth2.models import OAuth2Provider, RedirectURI, ScopeMapping

# The caller prepends DOMAIN and USERNAME from the private deployment profile.
slug = "mastodon"
name = "Confidential OIDC: mastodon"
callback = f"https://{DOMAIN}/auth/auth/openid_connect/callback"
redirect = [RedirectURI(matching_mode="strict",url=callback)]
user = User.objects.get(username=USERNAME,is_active=True)
scopes = [ScopeMapping.objects.get(managed="goauthentik.io/providers/oauth2/scope-"+s) for s in ("openid","profile","email")]
authorization = Flow.objects.get(slug="default-provider-authorization-implicit-consent")
invalidation = Flow.objects.get(slug="default-provider-invalidation-flow")
signing = CertificateKeyPair.objects.get(name="authentik Self-signed Certificate")
changed=False
with transaction.atomic():
    app = Application.objects.filter(slug=slug).first()
    provider = OAuth2Provider.objects.filter(name=name).first()
    if app is None and provider is None:
        assert not OAuth2Provider.objects.filter(name__icontains="mastodon").exists(), "Conflicting provider"
        provider=OAuth2Provider(
            name=name,client_id=secrets.token_urlsafe(24),client_secret=secrets.token_urlsafe(48),
            client_type="confidential",grant_types=["authorization_code","refresh_token"],
            sub_mode="user_uuid",issuer_mode="per_provider",include_claims_in_id_token=True,
            authorization_flow=authorization,invalidation_flow=invalidation,signing_key=signing)
        provider.redirect_uris=redirect
        provider.save()
        provider.property_mappings.set(scopes)
        app=Application.objects.create(slug=slug,name="Mastodon",provider=provider,
              meta_launch_url=f"https://{DOMAIN}/",policy_engine_mode="all")
        PolicyBinding.objects.create(target=app,user=user,enabled=True,negate=False,order=0)
        changed=True
    else:
        assert app and provider and app.provider_id==provider.pk,"Incomplete or conflicting existing client"
        assert provider.client_type=="confidential" and provider.sub_mode=="user_uuid" and provider.issuer_mode=="per_provider"
        assert provider.redirect_uris==redirect and set(provider.grant_types)=={"authorization_code","refresh_token"}
        assert provider.authorization_flow_id==authorization.pk and provider.invalidation_flow_id==invalidation.pk
        assert set(provider.property_mappings.values_list("pk",flat=True))=={s.pk for s in scopes}
        assert app.meta_launch_url==f"https://{DOMAIN}/" and app.policy_engine_mode=="all"
        assert list(PolicyBinding.objects.filter(target=app).values_list("user_id","group_id","policy_id","enabled","negate"))==[(user.pk,None,None,True,False)],"Unexpected authorization bindings"
    # Values travel only into the calling process, which persists them at 0600.
    print("OIDC_RESULT="+json.dumps({"client_id":provider.client_id,"client_secret":provider.client_secret,
        "subject":str(user.uuid),"username":user.username,"changed":changed}))
