---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at ed29d0e (targets, list, doctor, certs status; Receive-DockerHostCertificate via certs push -From copies Certs/<name>/ into the dev box's own layout)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 at ed29d0e (Receive-DockerHostCertificate: cert.pem, chain.pem, fullchain.pem, privkey.pem, cert.pfx, .renewed-at into the local Certs/<name>/)"
  - "connectomes-deploy:host/example.targets.psd1 and host/example.host.secrets.env at ed29d0e (targets hold Ssh, Root, Stacks, Repos, no secrets; GITHUB_TOKEN is a personal access token; docker login ghcr.io -u <github-user>)"
  - "connectomes-deploy:host/example.host.env at ed29d0e (TLS_EMAIL contact address; TLS_MODE)"
  - "connectomes-deploy:bootstrap-ubuntu.sh at ed29d0e (deploy user in the docker group; --harden-ssh)"
  - "Viking:deploy/examples/example.tls-eab.env at f73d7ea3a (TLS_EAB_KID and the HMAC key in Run/viking-certs/secrets/secrets.env)"
  - "Written from the code at the commits above and the pages linked. No host, account, key or secret was changed for this page."
---

# Hand a host over to another operator

The outgoing side of a handover: write down what no command shows, give the next operator their own access, move
every token that is on your accounts to theirs, then remove your keys, logins and local copies.

The incoming operator's side is [Take over a host from another operator](take-over-a-host-from-another-operator.md):
they audit the hosts read-only while you can still answer. Do this page with them, over a few days, and agree one
date on which your access ends.

Placeholders: `<host>` is a target key in the dev box's `Run/_host/targets.psd1` (for example `web`), `<you>` your
key's comment or account name, `<them>` the incoming operator's. Commands run on the dev box in PowerShell 7 unless a
step says "on the host".

```{important}
Never hand over a secret's value: not in chat, e-mail, a ticket or the handover note. The values stay on the hosts,
where the incoming operator can already read them. What moves is ownership: tokens on your accounts are replaced by
tokens on theirs.
```

## 1. Give the incoming operator their own access

1. **Their key, not yours.** They send you their public key; add it to the deploy account of each Linux host, and
   to `administrators_authorized_keys` on the IIS host
   ([Ports and remote access](../reference/ports-and-remote-access.md), SSH access). Never copy your private key to
   them.
2. **The targets file.** Give them your `D:\Docker\Run\_host\targets.psd1`. It holds names and paths, no secrets.
3. **Check from their dev box**, with them:

   ```powershell
   stack.ps1 targets
   stack.ps1 doctor -Target <host>
   ```

   Every host they will run is a row, and the doctor runs without a password prompt.
4. **Their roles elsewhere.** Ask the owners to add them: the SQL Server owner, the NAS owner, IT for DNS, the
   firewall and the load balancer, and the GitHub owner for package access. In Identity's management site, give
   them the **Administrator** role if they will manage users
   ([Manage users and permissions](manage-users-and-permissions.md), "Who can grant what").

## 2. Write the handover note

One note for all your hosts. Names, dates and counts only, never values. The incoming operator keeps it with their
operator notes. Fill in what no command shows; their audit reads the rest from the hosts.

% check: skip a note template, not a command
```text
Handover: <date>, from <you> to <them>. Access ends: <date>.

Hosts (stack.ps1 targets):
  <host>: role, stacks, anything run outside stack.ps1 and why

Backups:
  Host archives kept at: <place>; newest per host: <date>
  Database backups: owner <role>; last full/log per database: <dates>
  Last restore test: <date or never>

Certificates:
  TLS_MODE on the web host: <mode>; expires <date>
  Hosts that get it by push: <list>; last push: <date>
  The working Identity's certificate: expires <date>

On my accounts (each must move, section 3):
  GITHUB_TOKEN per host: <host>: my token, expires <date>
  ACME / DNS / licence accounts: <which>
  TLS_EMAIL / contact addresses that are my own mailbox: <which>

Secrets I hold a copy of outside the hosts (rotate after I leave):
  <KEY> (<where my copy was>), ...

People: SQL Server owner, NAS owner, IT contacts (DNS, firewall, balancer)

Open: incidents, planned changes, held work, normal doctor warnings
```

Where to look for each line:

| Line | Source |
|---|---|
| Hosts, stacks | `stack.ps1 targets`; containers outside the stacks: [Find containers a host runs outside its stacks](find-containers-a-host-runs-outside-its-stacks.md) |
| Certificates | `stack.ps1 certs status -Target <host>`; the working Identity's: [Renew the Identity certificate](renew-the-identity-certificate.md) |
| Tokens on your accounts | GitHub, **Settings > Developer settings > Personal access tokens**: each token's name and expiry |
| Normal doctor warnings | [Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md) |

## 3. Move what is on your accounts

Each of these stops working when your account goes. Replace it first, check it, and only then delete yours.

| What | Replace with | Page |
|---|---|---|
| `GITHUB_TOKEN` on each host | A token on their GitHub account, one per host; `docker login ghcr.io` again on that host | [Rotate a secret](rotate-a-secret.md), "Other secrets" |
| `TLS_EMAIL` (expiry notices), when it is your own mailbox | A group mailbox | [Set up accounts and tokens](accounts-and-tokens.md), step 3; the existing account: [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md), "On `stack.ps1` hosts" |
| The ACME account key (`TLS_EAB_KID` and its HMAC key, `acme-eab` mode) | A key IT issues to them | [Switch the web host between Let's Encrypt and ACME-EAB](switch-the-web-host-between-lets-encrypt-and-acme-eab.md) |
| The Cloudflare token of the dev box's certificate renewers (`viking-certs` and the section-correction, segmentation and gallery renewers) | A token on their Cloudflare account | [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md), part A |
| The Duende licence, when the licence account is yours | Their account on the licence | [Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md) |
| A NAS share login that is your own | A service login from the NAS owner | [Set up accounts and tokens](accounts-and-tokens.md), step 1 item 7 |

After each `GITHUB_TOKEN` change, check the new login against a private package, as in
[Check and renew the hosts' registry tokens](check-and-renew-the-hosts-registry-tokens.md) (a public image pulls
with no login at all, so a pull proves nothing).

Then delete your old token on github.com.

## 4. Hand over your copies

1. **Host archives and backups** you keep: copy them to the incoming operator's encrypted storage, have them check
   they open (`tar -tzf`), then delete yours by exact path.
2. **The certificate's private key on your dev box.** `stack.ps1 certs push -From web` relays through a temporary
   folder it removes, but a certificate the dev box already held stays in its own layout. Check, and delete it
   when you stop operating:

   ```powershell
   Get-ChildItem D:\Docker\Certs
   ```

   Delete only the `<name>` folder it lists, by its exact path.
3. **Settings and secrets on your dev box** (`D:\Docker\Run`), if the dev box stays yours and stops being an
   operator machine: delete the copies of host secrets and the targets file. If the dev box itself runs services
   (the working Identity, legacy deploys), it is not yours to wipe: hand it over as a host, with
   [Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md) in mind.
4. **Docker's login** on your dev box: `docker logout ghcr.io`.

## 5. Remove your keys and logins

On the agreed date, after the incoming operator has logged in with their own key that day.

1. **Your key on each Linux host**, on the host, as the deploy account. List the keys with their comments:

   ```bash
   ssh-keygen -lf ~/.ssh/authorized_keys
   ```

   Back the file up, delete the line that ends with your key's comment in an editor, then list again: your key is
   gone and theirs is there.

   ```bash
   cp ~/.ssh/authorized_keys ~/.ssh/authorized_keys.bak-$(date +%F)
   ```

   Keep your session open until the incoming operator has logged in once more, then delete the backup.
2. **Your own account**, if you had one on a host besides the deploy account: the incoming operator removes it, so
   that the removal is not done by the account itself:

   ```bash
   getent group sudo docker
   sudo deluser --remove-home <you>
   ```

   Members of `docker` control every container, and so the host.
3. **The IIS host:** remove your line from `C:\ProgramData\ssh\administrators_authorized_keys` the same way, and ask
   the host's Windows administrator (IT for a domain account) to take your account out of `Administrators`.
4. **Identity:** the incoming operator removes your **Administrator** role and any grants you no longer need
   ([Manage users and permissions](manage-users-and-permissions.md), "See and remove someone's access"). Your
   annotator account can stay.
5. **Other owners:** ask the SQL Server owner, the NAS owner, IT and the GitHub owner to remove your access.

## 6. After you leave

The incoming operator:

1. Runs [Take over a host from another operator](take-over-a-host-from-another-operator.md), section 6 ("Who can log
   in"), on each host: no key with your comment is left.
2. Replaces every secret your note lists under "Secrets I hold a copy of", at a time they announce
   ([Rotate a secret](rotate-a-secret.md)). Until every copy of a client secret matches, Identity refuses the
   service whose copy differs.
3. Keeps your contact for the questions the note didn't answer, for the time you agreed.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Permission denied (publickey)` for the incoming operator after section 5 | Their key was deleted with yours, or never added. | From your still-open session, restore the backup (`cp ~/.ssh/authorized_keys.bak-<date> ~/.ssh/authorized_keys`), then section 1.1 again. |
| `denied` from a pull of `ghcr.io/...` after your token was deleted | The host still logs in with your token. | Section 3, first row, on that host. |
| `No targets file at <path>` on their dev box | They have no `targets.psd1`. | Section 1.2. |
| Expiry notices still reach your mailbox | `TLS_EMAIL` or a renewer's contact address is still yours. | Section 3, second row. |
