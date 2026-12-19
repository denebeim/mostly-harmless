# Deepthot Mail Setup Guide

Mail for `@deepthot.org` is hosted on Mailcow at `mail.deepthot.org` with Single Sign-On (OIDC) via `auth.deepthot.org`, webmail via SOGo, and standard IMAP/SMTP access.

## Endpoints

| Service | URL / Host | Port | Security |
| --- | --- | --- | --- |
| Webmail (SOGo) | `https://mail.deepthot.org/SOGo` | `443` | HTTPS |
| User Portal (App Passwords, 2FA, Filters) | `https://mail.deepthot.org/user` | `443` | HTTPS |
| Incoming IMAP | `mail.deepthot.org` | `993` | SSL/TLS (`STARTTLS` on `143`) |
| Outgoing SMTP | `mail.deepthot.org` | `465` | SSL/TLS (`STARTTLS` on `587`) |

> [!NOTE]
> Use `mail.deepthot.org` as the server hostname for both IMAP and SMTP (do **not** use `imap.deepthot.org` or `smtp.deepthot.org`).

## 1. Webmail (SOGo)

1. Open [https://mail.deepthot.org/SOGo](https://mail.deepthot.org/SOGo).
2. Sign in with your full email address (`<user>@deepthot.org`) and password.

## 2. Create an App Password (for IMAP/SMTP Clients)

Accounts using Single Sign-On (`auth.deepthot.org`) authenticate IMAP and SMTP clients with an **App Password** rather than your SSO password:

1. Open [https://mail.deepthot.org/user](https://mail.deepthot.org/user) and click **Single Sign-On**.
2. Open the **App passwords** tab.
3. Click **Add app password**, give it a label (for example, `Thunderbird` or `Phone`), select **IMAP** and **SMTP**, and save the generated password.

## 3. Desktop & Mobile Client Settings (Thunderbird, Apple Mail, etc.)

Configure both incoming and outgoing servers manually if your client's autoconfig guesses `imap.` or `smtp.`:

- **Username:** Full email address (`<user>@deepthot.org` — not the bare local-part)
- **Authentication method:** `Normal password`
- **Password:** Your **App Password** (or mailbox password if not using OIDC)
- **Incoming (IMAP):** `mail.deepthot.org`, port `993`, `SSL/TLS` (alternative: port `143`, `STARTTLS`)
- **Outgoing (SMTP):** `mail.deepthot.org`, port `465`, `SSL/TLS` (alternative: port `587`, `STARTTLS`)

> [!TIP]
> In **Thunderbird**, changing an existing entry under **Outgoing Server (SMTP)** does not always update the account's active binding. Check **Account Settings → `<user>@deepthot.org` → Outgoing Server (SMTP)** and verify `mail.deepthot.org` is selected, and that its **User Name** is your full `<user>@deepthot.org` address.

## 4. Sub-Addressing (`+` and `-`) and Folder Filtering

Both `+` and `-` delimiters are enabled in Postfix and Dovecot (`recipient_delimiter = +-`). Anything after `+` or `-` in the local-part is delivered to your normal mailbox without creating an alias:

- `<user>+shopping@deepthot.org` or `<user>-shopping@deepthot.org`
- `<user>+bank@deepthot.org` or `<user>-bank@deepthot.org`

### What `+` / `-` tags are good for
- **Unique address per site/vendor:** Sign up with `<user>+vendor@deepthot.org` (or `<user>-vendor@deepthot.org` for sites that reject `+` in email validation).
- **Leak detection:** If spam arrives addressed to `<user>+acme@deepthot.org`, you know exactly who leaked or sold your address.
- **One-click kill switch:** Filter a compromised tag straight to **Trash** without changing your real email address anywhere else.
- **Automatic inbox triage:** Route receipts, newsletters, monitoring alerts, or bills into dedicated folders automatically.

### Filtering a tag into a dedicated folder (SOGo Sieve)

1. Open [https://mail.deepthot.org/SOGo](https://mail.deepthot.org/SOGo) and create the target folder (for example, `Shopping` or `Alerts`).
2. Go to **Preferences** (gear icon) → **Mail** → **Filters** → **Add Filter**.
3. Example rules:
   - **Route receipts/shopping:**
     - Match **Any** of: `To` or `Cc` **contains** `+shopping@` (add a second condition for `-shopping@` if you use `-`)
     - Action: **File the message in** → `Shopping` (and optionally **Stop processing filter rules**)
   - **Route monitoring/server alerts:**
     - Match **Any** of: `To` **contains** `+alerts@`
     - Action: **File the message in** → `Alerts`
   - **Mute a leaked tag:**
     - Match **Any** of: `To` **contains** `+leakedvendor@`
     - Action: **Discard the message** (or **File the message in** → `Trash`)

## 5. Spam Training (Rspamd)

Moving missed spam into **Junk** (or moving false positives out of **Junk** back to **Inbox**) in SOGo or any IMAP client automatically trains Rspamd's Bayesian filter.
