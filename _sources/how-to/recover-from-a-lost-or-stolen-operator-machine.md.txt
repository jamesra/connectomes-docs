---
page-kind: how-to
sources:
  - "connectomes-deploy:host/example.targets.psd1 at 226e8fa (targets hold Ssh user@host, Root, Stacks, Repos and Tunnels; no secrets)"
  - "connectomes-deploy:host/example.host.secrets.env at 226e8fa (GITHUB_TOKEN: read:packages on servers, write:packages on the machine that publishes)"
  - "connectomes-deploy:stack.ps1 at 226e8fa (certs push -From relays the certificate through a certs-relay-<guid> folder in the system temp folder and removes it; secrets copy -From local / -To local reads or writes this machine's host secrets file; -Sync fast-forwards the hosts' checkouts, which the host-built images are built from)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 at 226e8fa (Receive-DockerHostCertificate copies cert.pem, chain.pem, fullchain.pem, privkey.pem, cert.pfx into Certs/<name>/)"
  - "connectomes-deploy:bootstrap-ubuntu.sh at 226e8fa (deploy user in the docker group; --harden-ssh)"
  - "Viking:deploy/stacks.psd1 at f7af95b39 (viking-identity, viking-annotation, viking-corrections and viking-certs are built on the host from its checkout)"
  - "Microsoft Learn: OpenSSH key management for Windows (ssh-agent stores added private keys in the registry, protected for the Windows user, and loads them again after a restart)"
  - "Written from the code at the commits above and the pages linked. No host, key, token or account was changed for this page."
---

# Recover from a lost or stolen operator machine

When a laptop or desktop that deploys to the hosts is lost or stolen: remove its SSH key from every host first, then
revoke what it was signed in to, rotate any secret that was on it, and check the hosts for anything done since.

An {term}`operator machine` holds no host secrets when it is set up as
[Set up a new operator machine](set-up-a-new-operator-machine.md) describes, so most of the work is cutting off its
access. Its SSH key is the danger: with it, anyone can run `stack.ps1` on every host, and the deploy account is in
the `docker` group, which controls every container and so the host. Remove the key the same day, before anything
else, even if the machine is probably just mislaid. Adding a key back later costs minutes.

You need a second way in: another operator machine whose key is on the hosts, another operator, or the host's console
through its administrator. Commands marked "on the host" run there as the deploy account.

```{important}
Don't wait to find out whether the disk was encrypted or the key had a passphrase. On Windows, a key added to the
OpenSSH agent stays loaded after a restart, and anyone who can sign in to that Windows account can use it without the
passphrase.
```

## What was on it

Write down the date and hour it was last in your hands; every check below starts there. Then mark what the machine
held. The left column is what an operator machine holds by design; the right is what it may hold by mistake, and you
can no longer check it, so count it as leaked unless you checked it recently
([Set up a new operator machine](set-up-a-new-operator-machine.md), step 7).

| By design | Possibly, by mistake or by role |
|---|---|
| Your SSH private key (section 1) | A GitHub token with `write:packages`, if it published images (section 2) |
| `Run/_host/targets.psd1`: host names, login names and paths, no secrets (section 4) | Values in its {term}`host secrets file`, from `secrets copy -From local` or `-To local` (section 3) |
| Sign-ins to GitHub: `gh`, Git's credential manager, the browser (section 2) | The certificate's private key in `Certs/<name>/`, or in a `certs-relay-*` temporary folder left by an interrupted `certs push` (section 3) |
| Code checkouts | Host archives, database backups or the handover note of another operator (section 3) |
| Other browser sign-ins: Cloudflare, Duende, the domain, Identity's management site (section 2) | Viking signed in to Identity |

If the machine was the {term}`dev box`, it was a host, not only an operator machine: see
{ref}`If it was the dev box <if-it-was-the-dev-box>` at the end.

## 1. Remove its SSH key from every host (first, the same hour)

From your second way in, on each Linux host, for every account that had the key (the deploy account, and your own
account if you had one):

1. List the keys with their comments and fingerprints:

   ```bash
   ssh-keygen -lf ~/.ssh/authorized_keys
   ```

   The lost key is the one with that machine's comment (`deploy from <name>` in
   [Ports and remote access](../reference/ports-and-remote-access.md), SSH access). Write down its `SHA256:`
   fingerprint for the checks in section 5.
2. Back the file up, then delete that one line in an editor:

   ```bash
   cp ~/.ssh/authorized_keys ~/.ssh/authorized_keys.bak-$(date +%F)
   nano ~/.ssh/authorized_keys
   ```

3. List again: the lost key is gone, and the key you are using is still there. Keep this session open, log in once
   from a new session, then delete the backup.

On the IIS host, in PowerShell 7 as an administrator: the same line in
`C:\ProgramData\ssh\administrators_authorized_keys`. This prints each key's comment, not the key:

```powershell
Get-Content C:\ProgramData\ssh\administrators_authorized_keys | ForEach-Object { ($_ -split ' ')[-1] }
```

If the same key was also on GitHub (to push code): github.com, **Settings > SSH and GPG keys**, delete it.

## 2. Revoke its sign-ins (the same day)

On github.com, as each account that was signed in on the machine:

1. **Settings > Sessions**: sign out the sessions from that machine.
2. **Settings > Applications > Authorized OAuth Apps**: revoke **GitHub CLI** and **Git Credential Manager** (or
   whichever Git helper it used). This ends the tokens `gh` and Git stored there; sign in again on your other
   machines afterwards.
3. **Settings > Developer settings > Personal access tokens**: delete every token that was on the machine, above
   all a `write:packages` token for publishing. Make the replacement on the new machine
   ([Release Nornir images](release-nornir-images.md)). A host's own pull token was never on an operator machine and
   stays.

Then change the passwords of the other accounts the machine's browser or tools were signed in to: Cloudflare, the
Duende licence account, your Identity account, and your domain account (through IT). Changing a password doesn't sign
out an existing session everywhere, so where the service lists sessions, end them too.

## 3. Rotate the secrets that may have been on it

Only the rows you marked in "What was on it":

| On the machine | Do |
|---|---|
| A value in its host secrets file (a `VIKING_<CLIENT>_CLIENT_SECRET`, a token) | [Rotate a secret](rotate-a-secret.md), for each key that had a value |
| The certificate's private key (`Certs/<name>/`, a `certs-relay-*` folder) | [Reissue the shared certificate after a key leak](reissue-the-shared-certificate-after-a-key-leak.md): `stack.ps1 certs reissue` gets a new key and certificate and revokes the old one. It signs everyone out. |
| Host archives or database backups | Every secret inside them: the host secrets file, the run envs, Identity's key ring ([Rotate Identity's data-protection keys](rotate-identitys-data-protection-keys.md)), SQL passwords ([Rotate a secret](rotate-a-secret.md), "Other secrets") |
| Another operator's handover note | Nothing, if it held names and dates only, as it should |

## 4. The targets file

`targets.psd1` holds host names, login names, paths and tunnels, no secrets. Once section 1 is done, it lets nobody
in. Nothing to revoke; don't rename hosts or accounts for it.

## 5. Check the hosts (read-only)

From your second way in. Start every check at the date and hour you wrote down.

1. **Logins with the lost key**, on each Linux host:

   ```bash
   sudo journalctl -u ssh --since '<YYYY-MM-DD HH:MM>' | grep 'Accepted publickey'
   ```

   Each line ends in the fingerprint of the key that logged in. A line with the lost key's fingerprint means someone
   used it: go to "If the key was used", below. Also `last -a -n 50` for the accounts and source addresses.
2. **The IIS host:** its OpenSSH log, in PowerShell 7 as an administrator:

   ```powershell
   Get-WinEvent -LogName OpenSSH/Operational -MaxEvents 200 | Where-Object Message -match 'Accepted publickey' | Select-Object TimeCreated, Message
   ```

3. **Containers nobody started:** [Find containers a host runs outside its stacks](find-containers-a-host-runs-outside-its-stacks.md).
4. **Images:** each running container against the pinned release:
   [Find which build each service container runs](find-which-build-each-service-container-runs.md), step 4. This
   matters when the machine had a `write:packages` token: a pushed image reaches a host at its next pull.
5. **Code:** the Identity, annotation, corrections and `viking-certs` images are not published; each host builds
   them from its own checkout, which `-Sync` fast-forwards. So a commit pushed with the machine's GitHub sign-in reaches
   a host at its next `-Sync` and build. For each repository the hosts build from, list what was pushed since:

   ```bash
   git -C <checkout> fetch
   git -C <checkout> log --since='<YYYY-MM-DD HH:MM>' --format='%h %an %ad %s' origin/<branch>
   ```

   Every commit should be one you or a colleague recognise. Also read github.com, **Settings > Security log**, for
   the same period.
6. **Everything else**, from your new or second operator machine:

   ```powershell
   stack.ps1 doctor -Target all
   ```

   The same `[WARN]` lines as before the loss
   ([Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md)).

### If the key was used

Treat each host it reached as compromised: don't deploy to it, save its logs
([Save every host's logs before a restart, for an incident](save-every-hosts-logs-before-a-restart-for-an-incident.md)),
and run it as an incident ([Run an incident from first report to all-clear](run-an-incident-from-first-report-to-all-clear.md)).
Every secret on that host is then leaked, as in {ref}`If it was the dev box <if-it-was-the-dev-box>`. Tell Pitt IT's
security office.

## 6. Set up the replacement

[Set up a new operator machine](set-up-a-new-operator-machine.md), with a new key and a new comment. Then update the
calendar of tokens: the lost machine's publish token is gone, and its replacement has a new end date
([Keep one calendar of every expiring token, licence and certificate](keep-one-calendar-of-every-expiring-token-licence-and-certificate.md)).

(if-it-was-the-dev-box)=

## If it was the dev box

The {term}`dev box` runs services (the working Identity, its certificate renewers, legacy deploys), so its folders
held real secrets. Do sections 1, 2 and 5 as above, then count everything under its `D:\Docker` as leaked and replace
it, the services that sign people in first:

1. Identity's client secrets: [Rotate a secret](rotate-a-secret.md), every row.
2. Identity's key ring: [Rotate Identity's data-protection keys](rotate-identitys-data-protection-keys.md).
3. The Cloudflare token: [Rotate the Cloudflare token and the Let's Encrypt account](rotate-the-cloudflare-token-and-lets-encrypt-account.md), part A.
4. The Duende licence key: ask Duende for a new key, then
   [Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md).
5. SQL passwords in its env files: [Rotate a secret](rotate-a-secret.md), "Other secrets".
6. Its certificates' private keys: tell the deployment owner, as in section 3.

Where the services move while the dev box is gone:
[Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md) and
[Move Identity to another host](move-identity-to-another-host.md).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Permission denied (publickey)` for you after section 1 | You deleted your own key's line, or the wrong one. | From the session you kept open: `cp ~/.ssh/authorized_keys.bak-<date> ~/.ssh/authorized_keys`, then section 1 again. |
| No second way in to a host | Your only working key was on the lost machine. | Ask another operator, or the host's administrator for console access, to do section 1 for you. Then give them your new public key ([Set up a new operator machine](set-up-a-new-operator-machine.md), step 5). |
| `-- No entries --` from `journalctl -u ssh` | The SSH service has another name on that host, or the journal doesn't reach back that far. | `sudo journalctl -u sshd ...`, or `sudo grep 'Accepted publickey' /var/log/auth.log*`. |
| `gh` or `git push` fails on your other machines after section 2 | Revoking the OAuth app ended their tokens too. | Sign in again there (`gh auth login`). |
| `denied` from a pull of `ghcr.io/...` on a host | A host's pull token was deleted in section 2 by mistake. | [Check and renew the hosts' registry tokens](check-and-renew-the-hosts-registry-tokens.md), steps 2 and 3. |
