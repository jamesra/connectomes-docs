---
page-kind: how-to
sources:
  - "connectomes-deploy:host/example.host.secrets.env at fe8edf3 (GITHUB_TOKEN; docker login ghcr.io -u <github-user> once per host, password = this token)"
  - "connectomes-deploy:stack.ps1 at fe8edf3 (no docker login anywhere; -Images ghcr runs pull on the target before up, rebuild or restart; pull pulls registry images)"
  - "connectomes-deploy:lib/DotEnv.ps1 at fe8edf3 (Import-NornirDotEnvFile never loads GITHUB_TOKEN or GH_TOKEN into the host process)"
  - "connectomes-deploy:bootstrap-ubuntu.sh at fe8edf3 (installs jq and curl; the deploy user is in the docker group)"
  - "connectomes-deploy:.cursor/skills/deploy-compute-host/SKILL.md at fe8edf3 (denied after a successful login: not a classic token with read:packages, or a private package; the nornir image is public)"
  - "nornir:nornir-docker/docker-pull.ps1 (docker login ghcr.io with a token that has read:packages)"
  - "GitHub Docs, Working with the Container registry: GitHub Packages only supports authentication with a personal access token (classic); read:packages to pull"
  - "GitHub changelog 2021-07-26: API responses carry GitHub-Authentication-Token-Expiration for a token with an expiry"
  - "Written from the code at the commits above. The expiry check was run against a dummy token only; no host, token or login was changed for this page."
---

# Check and renew the hosts' registry tokens

Find which GitHub token each host pulls images with, by its name and expiry only, renew it before it expires
without stopping a service, and delete the old one.

A host pulls images from GitHub's container registry (`ghcr.io`) with the login Docker stored for the deploy account
in `~/.docker/config.json`. `stack.ps1` never logs in itself. The `GITHUB_TOKEN` line in the
{term}`host secrets file` (`/srv/docker/Run/_host/secrets/secrets.env`) is the copy you log in from; keep the two the
same. First set-up of a token: [Set up accounts and tokens](accounts-and-tokens.md), step 2.

Running containers never use the token. An expired or deleted token only makes the next pull fail (`-Images ghcr`,
`stack.ps1 <stack> pull`); nothing that runs stops. So renewal needs no window, only no pull in the minute you switch.

Placeholders: `<host>` is a target key in `targets.psd1`, `<github-user>` the GitHub account that owns the token.
Commands marked "on the host" run there over SSH as the deploy account (the `Ssh` login in `targets.psd1`), never with
`sudo`: `sudo docker login` would store the login for root, which `stack.ps1` doesn't use.

```{important}
Never print a token: not with `cat`, `echo`, `docker login -p`, or in a ticket. Every command here prints only the
account name, dates, scopes or a yes/no comparison.
```

## The token each host needs

- **Kind:** a personal access token **(classic)** with the one scope `read:packages`. The registry accepts only
  classic tokens
  ([GitHub Docs](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)).
  A classic token reads every package its account can see, so give it nothing else.
- **One per host**, with a note that names the host, for example `ghcr-pull web 2027-03`. Then the token list on
  github.com tells you which host uses which token, and deleting one affects one host.
- **An expiry**, with a different date for each host, so a host's expiry date identifies its token (step 1).

Only Linux hosts that pull from GHCR need one. The IIS host runs no Docker. A machine that publishes images needs
`write:packages` instead ([Release Nornir images](release-nornir-images.md)); an
[operator machine](set-up-a-new-operator-machine.md) that only deploys needs none.

## 1. Find which token a host uses

On the host:

1. The account it logs in as:

   ```bash
   jq -r '.auths["ghcr.io"].auth // empty' ~/.docker/config.json | base64 -d | cut -d: -f1
   ```

   It prints `<github-user>`. Nothing printed: the host has no stored login (it can pull only public images), or
   Docker keeps logins in a credential helper (`jq -r '.credsStore // empty' ~/.docker/config.json` prints its
   name); in that case use the helper's own list command.

2. The token's expiry and scopes, from GitHub's API. The token goes to `curl` through a file descriptor, not the
   command line:

   ```bash
   curl -s -o /dev/null -D - -H @<(printf 'Authorization: Bearer %s\n' "$(jq -r '.auths["ghcr.io"].auth // empty' ~/.docker/config.json | base64 -d | cut -d: -f2-)") https://api.github.com/user | grep -i -e '^HTTP' -e '^github-authentication-token-expiration' -e '^x-oauth-scopes'
   ```

   A working token prints three lines:

   % check: skip example output, not a command
   ```text
   HTTP/2 200
   github-authentication-token-expiration: <date and time> UTC
   x-oauth-scopes: read:packages
   ```

3. Whether the secrets file holds the same token. This compares checksums and prints `same` or `different`:

   ```bash
   a=$(grep '^GITHUB_TOKEN=' /srv/docker/Run/_host/secrets/secrets.env | cut -d= -f2- | sha256sum)
   b=$(jq -r '.auths["ghcr.io"].auth // empty' ~/.docker/config.json | base64 -d | cut -d: -f2- | sha256sum)
   [ "$a" = "$b" ] && echo same || echo different
   ```

4. On github.com, signed in as `<github-user>`: **Settings > Developer settings > Personal access tokens > Tokens
   (classic)**. The token with this host's note and the expiry from item 2 is the one. Its **Last used** line
   confirms it is in use.

Record per host: account, token note, expiry. Names and dates only. Do this for every host each month, and when
GitHub e-mails the owner that a token is about to expire.

## 2. Make the new token

On github.com, as the account that will own it: **Settings > Developer settings > Personal access tokens > Tokens
(classic) > Generate new token (classic)**.

1. **Note:** the host and month, for example `ghcr-pull web 2027-03`.
2. **Expiration:** a custom date, different from the other hosts' tokens.
3. **Scopes:** `read:packages` only.
4. **Generate token.** GitHub shows it once. Keep the page open for step 3; don't paste it anywhere else.

## 3. Switch the host to it

On the host, at a time no one is deploying to it:

1. Open the secrets file in an editor and replace the value after `GITHUB_TOKEN=` with the new token (an editor
   keeps it out of the shell history):

   ```bash
   nano /srv/docker/Run/_host/secrets/secrets.env
   ```

2. Log Docker in from the file:

   ```bash
   grep '^GITHUB_TOKEN=' /srv/docker/Run/_host/secrets/secrets.env | cut -d= -f2- | docker login ghcr.io -u <github-user> --password-stdin
   ```

   It prints `Login Succeeded`, after a warning that the password is stored unencrypted in `config.json`; that is
   normal on a server. The new login replaces the old one in one step.

3. Check: step 1, items 2 and 3, show the new expiry and `same`.
4. Check that it can read a private package. A public image (the published Nornir image) pulls without any login,
   so it proves nothing. Use an image from a private package this host runs; this reads only its manifest:

   ```bash
   docker buildx imagetools inspect ghcr.io/jamesra/<private package>:<tag>
   ```

   It prints `Name:`, `MediaType:` and `Digest:` lines. Which packages are private: **Packages** on the owner's
   GitHub profile, each package's **Package settings**.

Running containers carry on throughout. Close the github.com page.

## 4. Delete the old token

Only after every host that used it shows the new expiry (step 1, item 2):

1. On github.com, **Tokens (classic)**: delete the token with the old note.
2. On the host, step 1, item 2 again: still `HTTP/2 200` with the new expiry.

## When a token expired or leaked

- **Expired:** pulls fail with `denied`; running containers are not affected. Do steps 2 to 4 now.
- **Leaked** (printed in a log, pasted in chat, committed): delete it on github.com first. Pulls on that host fail
  until step 3 is done; nothing that runs stops. Then do steps 2 and 3, and tell the token's owner.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `HTTP/2 401` from step 1, item 2 | The stored token expired or was deleted, or the host has no stored login. | Steps 2 and 3. |
| `HTTP/2 200` but no `github-authentication-token-expiration` line | The token never expires. | Replace it with one that does (steps 2 to 4). |
| `x-oauth-scopes` lists more than `read:packages` | The token can do more than pull. | Replace it with a `read:packages`-only token (steps 2 to 4). |
| `different` from step 1, item 3 | Someone logged in by hand with another token, or edited the file without logging in. | Step 3, items 1 to 3, with the token you mean to keep. |
| `denied` from a pull or `imagetools inspect` after `Login Succeeded` | Not a classic token, no `read:packages`, or the owner's account can't see that package. | A classic token with `read:packages` from an account with access (step 2). |
| `Error: Cannot perform an interactive login from a non TTY device` | `docker login` got the token on a pipe without `--password-stdin`. | Step 3, item 2, as written. |
| Step 1, item 1 prints nothing, and `credsStore` prints nothing too | No login on this host for `ghcr.io`, or you ran it as another account. | Run it as the deploy account; if there is still none, steps 2 and 3. |
| The login works as you, but `stack.ps1 ... -Target <host> -Images ghcr` gets `denied` | You logged in as another account than the `Ssh` login in `targets.psd1`, or with `sudo`. | Step 3 again as the deploy account, without `sudo`. |
