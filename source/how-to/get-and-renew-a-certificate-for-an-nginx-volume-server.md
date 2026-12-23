---
page-kind: how-to
sources:
  - "Viking:Servers/certbot/renew-loop.sh (modes; names.d read on every cycle; --keep-until-expiring --expand; publishes /certs/<TLS_CERT_NAME>/; restarts running containers labelled TLS_RELOAD_LABEL, default viking.tls-reload; 'certbot failed; details in /var/log/letsencrypt/letsencrypt.log')"
  - "Viking:Servers/certbot/docker-compose.yml (DOCKER_CERTS_DIR:/certs, webroot /var/www/certbot, names.d at /etc/viking-certs/names.d, Docker socket)"
  - "Viking:Servers/certbot/Dockerfile (image built from the Viking checkout; entrypoint renew-loop.sh)"
  - "Viking:Servers/proxy/docker-compose.yml and templates/http.conf.template (port 80 serves /.well-known/acme-challenge/ from the viking-certs webroot for every name)"
  - "Viking:Servers/proxy/templates/stream.conf.template (443 SNI passthrough; include /etc/nginx/models.d/*.map)"
  - "Viking:Servers/proxy/templates/identity.conf.template (certificate paths in a map, so nginx starts before the first certificate exists)"
  - "Viking:deploy/stacks.psd1 (viking-certs DataDirs names.d; viking-proxy DataDirs models.d)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (writes only segmentation.map and segmentation.names in those folders)"
  - "connectomes-deploy:stack.ps1 (certs status|letsencrypt|acme-eab|manual; restart)"
  - "rehearsal 2026-12-06, throwaway containers only: viking-certs built from Viking Servers/certbot at 665aeebab in letsencrypt mode against a Pebble test CA (ghcr.io/letsencrypt/pebble, certificates valid 20 days so every check renews) and an nginx:stable-alpine volume server serving a copy of the Nornir tutorial volume: nginx -t passed before any certificate existed; the first --once issued, published /certs/volumes/ and restarted the labelled nginx; a second --once renewed and restarted it again; the served certificate named the volume host. A name with no DNS failed the order (message below). The same certificate and a hand-written models.d/volumes.map behind the viking-proxy templates (nginx:stable): nginx -t passed, the proxy passed the volume name through by SNI, and the VikingXML answered 200 with Last-Modified"
---

# Get and renew a certificate for an nginx volume server

Give the nginx server that publishes volume images a public certificate, and keep it renewed without anyone
remembering to.

Viking and the segmentation server refuse a certificate they cannot check. When a volume server's certificate expires,
every annotator's Viking stops loading that volume's tiles at once, and the segmentation server stops proposing
outlines for it. Use the one renewer the other services already use, `viking-certs`, so the volume server renews on
the same schedule and fails in the same, already-watched place.

The server itself (headers, `Last-Modified`, `404`s) is on
[Serve a volume over HTTPS for Viking and the segmentation server](serve-a-volume-over-https-for-viking-and-the-segmentation-server.md).
This page replaces its `ssl_certificate` lines and its self-signed rehearsal certificate.

## Choose your case

| The volume server runs on | Who answers ports 80 and 443 | Follow |
|---|---|---|
| A `stack.ps1` web host that already runs `viking-proxy` and `viking-certs` | `viking-proxy` | [Case A](#case-a-a-host-with-viking-proxy-and-viking-certs) |
| A server of its own (a lab machine with only nginx and Docker) | The volume nginx itself | [Case B](#case-b-a-server-of-its-own) |
| A host that receives its certificate from the web host (`TLS_MODE=manual`, the compute host) | `viking-proxy` on the web host | Case A on the web host; then copy the certificate across with `stack.ps1 certs push` ([TLS](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/tls.rst), Renewal) |
| A certificate your IT department issues by hand | Either | Your case, with `TLS_MODE=manual`: put the files in with `stack.ps1 certs manual` ([TLS](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/tls.rst), Modes) |

Both cases need a DNS name for the volume server that resolves, from the internet, to the host that answers port
80. The certificate authority fetches a challenge file over plain HTTP on port 80 before it issues.

## Case A: a host with viking-proxy and viking-certs

`viking-proxy` already answers every name's challenge on port 80 and passes HTTPS through by name (SNI) to each
service's own port. The volume nginx needs only an HTTPS port, the shared certificate and a restart label. In the
commands, `<root>` is the host's `NORNIR_DOCKER_USER_ROOT` ([Host layout](../reference/host-layout.md)) and
`volumes.example.org` stands for your volume server's name.

1. Add the name to the certificate. `viking-certs` adds every name in `names.d/*.names` (one per line) on its next
   check:

   ```bash
   echo volumes.example.org > <root>/Data/viking-certs/names.d/volumes.names
   ```

   Skip this if the name is already in `TLS_HOSTNAMES` in `host.env`.

2. Send the name to the volume server. The proxy includes every `models.d/*.map` file in its SNI map; pick a free
   host port (here 8460):

   ```bash
   echo 'volumes.example.org host.docker.internal:8460;' > <root>/Data/viking-proxy/models.d/volumes.map
   ```

   `stack.ps1 viking-segmentation model` writes only `segmentation.map` and `segmentation.names`, so it leaves both
   files alone.

3. Write the volume server's configuration: the HTTPS `server` block from
   [Serve a volume over HTTPS](serve-a-volume-over-https-for-viking-and-the-segmentation-server.md), step 1, with its
   two certificate lines replaced as below. Leave out its port 80 `server` block: the proxy owns port 80. Replace
   `volumes` in the paths with the host's `TLS_CERT_NAME`.

   % check: skip nginx configuration; tested behind the viking-proxy templates (see sources)
   ```nginx
   # Read on each TLS handshake, so nginx starts even before the first certificate exists.
   map $ssl_server_name $volume_cert { default /certs/volumes/fullchain.pem; }
   map $ssl_server_name $volume_key  { default /certs/volumes/privkey.pem; }

   server {
       listen 443 ssl;
       ssl_certificate     $volume_cert;
       ssl_certificate_key $volume_key;
       # ... the rest of the HTTPS block, unchanged
   }
   ```

4. Start the volume nginx with the certificates read-only and the label the renewer looks for:

   % check: skip docker run of a hand-kept nginx container; rehearsed (see sources)
   ```bash
   docker run -d --name volumes-nginx --restart unless-stopped -p 8460:443 \
     --label viking.tls-reload=true \
     -v /srv/volumes-nginx/volumes.conf:/etc/nginx/conf.d/default.conf:ro \
     -v <root>/Certs:/certs:ro \
     -v /srv/volumes:/srv/volumes:ro \
     nginx:stable-alpine
   ```

5. Load the new `models.d` line in the proxy with a test and a reload (no other name stops), then restart the
   renewer (it checks at start, and adds the new name):

   ```powershell
   stack.ps1 viking-proxy exec -- nginx -t
   stack.ps1 viking-proxy exec -- nginx -s reload
   stack.ps1 viking-certs restart
   ```

6. Check: [step C](#c-check-the-certificate-the-server-sends).

## Case B: a server of its own

The volume nginx answers port 80 itself, and `viking-certs` runs beside it as a plain container. You need a Viking
checkout on the server to build the renewer's image (it is not published).

1. Build the renewer's image:

   ```bash
   docker build -t viking-certs <Viking checkout>/Servers/certbot
   ```

2. Make the folders the two containers share:

   ```bash
   sudo mkdir -p /srv/volumes-nginx/certs /srv/volumes-nginx/webroot /srv/volumes-nginx/logs
   ```

3. Write the configuration: [Serve a volume over HTTPS](serve-a-volume-over-https-for-viking-and-the-segmentation-server.md),
   step 1, with two changes. Add the challenge location to the port 80 `server` block, and replace the certificate
   lines as in case A, step 3:

   % check: skip nginx configuration; tested in an nginx:stable-alpine container (see sources)
   ```nginx
   server {
       listen 80;
       server_name _;

       # The certificate authority's HTTP-01 challenge, from the folder viking-certs writes.
       location ^~ /.well-known/acme-challenge/ {
           root /var/www/certbot;
           default_type text/plain;
           try_files $uri =404;
       }

       location / {
           return 301 https://$host$request_uri;
       }
   }
   ```

4. Start the volume nginx:

   % check: skip docker run of a hand-kept nginx container; rehearsed (see sources)
   ```bash
   docker run -d --name volumes-nginx --restart unless-stopped -p 80:80 -p 443:443 \
     --label viking.tls-reload=true \
     -v /srv/volumes-nginx/volumes.conf:/etc/nginx/conf.d/default.conf:ro \
     -v /srv/volumes-nginx/certs:/certs:ro \
     -v /srv/volumes-nginx/webroot:/var/www/certbot:ro \
     -v /srv/volumes:/srv/volumes:ro \
     nginx:stable-alpine
   ```

5. Get the first certificate. `--once` runs one check and exits nonzero on failure. `TLS_EMAIL` gets the
   authority's expiry warnings:

   % check: skip needs a public name and the real certificate authority
   ```bash
   docker run --rm \
     -e TLS_MODE=letsencrypt -e TLS_HOSTNAMES=volumes.example.org -e TLS_CERT_NAME=volumes \
     -e TLS_EMAIL=you@example.org \
     -v /srv/volumes-nginx/certs:/certs -v /srv/volumes-nginx/webroot:/var/www/certbot \
     -v /srv/volumes-nginx/logs:/var/log/letsencrypt -v /var/run/docker.sock:/var/run/docker.sock \
     viking-certs --once
   ```

   The end of a good run:

   ```text
   Successfully received certificate.
   [viking-certs] Published volumes to /certs/volumes (notAfter=...).
   [viking-certs] Restarting volumes-nginx to load the new certificate.
   ```

   While you try things out, add `-e TLS_STAGING=1`: the staging authority has no rate limits, and its certificates
   are not trusted. The next run without it replaces the staging certificate by itself.

6. Keep it renewed. The same command without `--rm` and `--once`, left running, checks every 12 hours
   (`TLS_RENEW_INTERVAL_HOURS`) and renews when fewer than 30 days remain:

   % check: skip needs a public name and the real certificate authority
   ```bash
   docker run -d --name viking-certs --restart unless-stopped \
     -e TLS_MODE=letsencrypt -e TLS_HOSTNAMES=volumes.example.org -e TLS_CERT_NAME=volumes \
     -e TLS_EMAIL=you@example.org \
     -v /srv/volumes-nginx/certs:/certs -v /srv/volumes-nginx/webroot:/var/www/certbot \
     -v /srv/volumes-nginx/logs:/var/log/letsencrypt -v /var/run/docker.sock:/var/run/docker.sock \
     viking-certs
   ```

   For an authority that needs an account binding (InCommon through IT), use `TLS_MODE=acme-eab` with
   `TLS_ACME_SERVER`, `TLS_EAB_KID` and `TLS_EAB_HMAC_KEY` ([TLS](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/tls.rst),
   Modes).

## C. Check the certificate the server sends

From a computer outside the host's network, the way annotators reach it:

```bash
openssl s_client -connect volumes.example.org:443 -servername volumes.example.org </dev/null 2>/dev/null |
  openssl x509 -noout -issuer -enddate -ext subjectAltName
```

The names must include the volume server's name, and the issuer must be a public authority. Then run the header
checks of [Serve a volume over HTTPS](serve-a-volume-over-https-for-viking-and-the-segmentation-server.md), step 3,
without `-k`.

## What a renewal does to the volume server

When the published files change, the renewer restarts every running container on the host labelled
`viking.tls-reload=true`, because most services read their certificate only at start. The volume nginx restarts
with them. A Viking that asks for a tile during the restart counts a failed check; it stops rechecking tiles only
after 5 failures in a row, so a restart at each renewal (about every 60 days for a Let's Encrypt certificate) does
not disturb annotators.

Containers without the label keep the old certificate in memory until they restart, and serve it after it expires.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Domain: volumes.example.org` `Type: connection` `Detail: ... no such host`, `Some challenges have failed.` | The name does not resolve yet, so the authority cannot fetch the challenge. One bad name fails the whole order. | Make the DNS record first; or take the name out of `names.d` / `TLS_HOSTNAMES` until it exists. |
| `Type: unauthorized` or `connection` with a `404` or a timeout on `/.well-known/acme-challenge/...` | Port 80 does not reach the challenge folder: a firewall, another server on port 80, or (case B) the location block missing. | Open port 80 to the internet; check `curl http://<name>/.well-known/acme-challenge/x` answers `404` from your nginx, not a timeout. |
| `[viking-certs] certbot failed; details in /var/log/letsencrypt/letsencrypt.log` | Any failed issuance. The last good certificate stays published. | Read that log (`Logs/viking-certs/` on a `stack.ps1` host; the `logs` folder in case B). The renewer retries in 10 minutes. |
| `[viking-certs] No running container carries viking.tls-reload=true; nothing to restart.` | The volume nginx lacks the label, or was not running. | Recreate it with `--label viking.tls-reload=true`. |
| `[viking-certs] No Docker socket at /var/run/docker.sock; restart the TLS services yourself.` | The renewer was started without the socket mount. | Add `-v /var/run/docker.sock:/var/run/docker.sock`. |
| `nginx: [emerg] cannot load certificate "/certs/..."` and nginx does not start | The configuration names the files directly, and they do not exist yet. | Use the `map` form from case A, step 3. |
| A browser accepts the server, but the segmentation server logs `unable to get local issuer certificate` | The server sends the certificate without its chain. | Point `ssl_certificate` at `fullchain.pem`, not `cert.pem`. |
| Viking cannot open the VikingXML over `https` | The name in the VikingXML `path` is not on the certificate. | Compare the names from step C with the address in the VikingXML. |
| `requests.exceptions.SSLError: ... CERTIFICATE_VERIFY_FAILED` when the renewer contacts the authority | The renewer does not trust the authority's own address: a proxy that intercepts HTTPS, or a private authority. | Let the host reach the authority directly. |
