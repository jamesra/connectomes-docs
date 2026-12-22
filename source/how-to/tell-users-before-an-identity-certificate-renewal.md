---
page-kind: how-to
sources:
  - "Viking:Servers/certbot/renew-loop.sh (viking-certs: certbot certonly --keep-until-expiring every TLS_RENEW_INTERVAL_HOURS, 12 by default, no --reuse-key; restarts every container labelled viking.tls-reload=true when the certificate changes)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (the Identity service carries viking.tls-reload: \"true\"); D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml on the dev box (the same label; /certs mounted read-only from D:/Docker/Certs)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs (key ring wrapped with the TLS certificate)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (the TLS certificate is the token-signing credential)"
  - "certbot defaults: renew when fewer than 30 days are left; a new private key at each renewal unless reuse_key is set"
  - "Read-only checks on the dev box, 2026-12-21: viking-certs-viking-certs-1 (mode dns-cloudflare, lineage codepharm.net, expiry 2027-03-18 20:04 UTC, renewal config without reuse_key, checks every 12 hours at times that drift by a few minutes); its log lines; the Identity container's /certs mount and viking.tls-reload label"
---

# Tell users before an Identity certificate renewal

Find when the working Identity's TLS certificate will renew, and tell annotators beforehand that they will have to
sign in again.

Each renewal signs everyone out. Certbot makes a new private key at every renewal, and Identity uses that key both to
unwrap its [key ring](rotate-identitys-data-protection-keys.md) and to sign tokens
([Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md)). When Identity
restarts with the new certificate, browser sign-ins, e-mailed links and the tokens Viking holds stop working. Accounts,
groups and volume grants are not touched. It will happen at every renewal until the code change in
[Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md), Options, option 4.

## When a renewal happens

| Identity | Renewed by | When | Identity restarts |
|---|---|---|---|
| The working Identity on the [dev box](../reference/host-layout.md#dev-box) | `viking-certs-viking-certs-1` ([Renew the Identity certificate](renew-the-identity-certificate.md)) | At the first check after fewer than 30 days are left. It checks at its start and every 12 hours after. | At once: `viking-certs` restarts every container labelled `viking.tls-reload`, Identity among them. Sign-in is down for about a minute. |
| A `viking-identity` stack | `viking-certs` | The same rule, every `TLS_RENEW_INTERVAL_HOURS` (12 by default). | At once: `viking-certs` restarts every container labelled `viking.tls-reload`, Identity among them. |

Let's Encrypt certificates last 90 days, so a renewal comes about every 60 days.

## 1. Find the date

In PowerShell 7, anywhere with internet access, run step 2 of
[Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md). `RenewsFrom`
is the earliest time the renewal can happen (the expiry date less 30 days).

## 2. Find the hour

On the dev box, the times of the renewer's last checks (one `certbot certonly` line each):

% check: skip runs on the dev box
```powershell
docker logs -t --tail 200 viking-certs-viking-certs-1 | Select-String 'certbot certonly'
```

The renewal happens at the first check after `RenewsFrom`: take the last check's time and add 12 hours until you
pass `RenewsFrom`. Each check comes a few minutes later than the one before, and a restart of the renewer (a reboot,
a Docker Desktop restart) starts a new 12-hour cycle, so look again the day before.

To make it happen at an hour you choose: after `RenewsFrom` and before the next scheduled check, restart the renewer
([Renew the Identity certificate](renew-the-identity-certificate.md), step 3). It renews at its start, and Identity
restarts as soon as the certificate is published.

## 3. Post the notice

Post in the lab's Slack a few days before, and again on the day an hour before
([Tell users about a change](tell-users-about-a-change.md) for the channel). Times in the lab's time zone, with the
weekday:

% check: skip message text, not a command
```text
Sign-out: the sign-in certificate renews on <weekday date>, at about <time> <time zone>.
Affects: every volume.
Stops: for about a minute, Viking cannot sign in. After that, you are signed out of Viking, the segmentation galleries, the review site and the Identity site.
Still works: your account, your volumes and your permissions are unchanged. Nothing you saved is lost.
You need to: save your edits before <time>. Afterwards, close and reopen Viking and sign in again; sign in again on any web page that asks.
If you asked for a confirmation or password-reset e-mail before <time> and haven't used it, ask for a new one.
I will post here when it is over.
```

## 4. After the renewal

1. Check that Identity serves the new certificate: step 2 of
   [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md) shows the new
   `NotBefore`, and its `Kid` is in step 1's list.
2. Open a volume in Viking ([Check the services each day](check-the-services-each-day.md), step 4).
3. Post in the same thread: "The certificate renewed at <time>. Please sign in again if you haven't."

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| People were signed out with no notice | The renewal came before you looked (step 2's cycle moved after a restart). | Post the notice now with "it happened at <time>". |
| `IDX10503` lines in a service log for up to an hour after the renewal | Tokens signed before the renewal. | Nothing; the people sign in again. More than an hour later: [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md), step 4. |
| Viking signs in after the renewal, but a volume on the IIS annotation service refuses its calls | That service keeps Identity's key list for up to 12 hours. | [Check Identity's token-signing keys](check-identitys-token-signing-keys-and-what-idx10503-means.md), Troubleshooting. |
| The renewal didn't happen on the expected day | The renewer failed. | [Renew the Identity certificate](renew-the-identity-certificate.md), step 2; post a new date once it works. |
