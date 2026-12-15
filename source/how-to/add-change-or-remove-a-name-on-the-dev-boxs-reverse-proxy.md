---
page-kind: how-to
sources:
  - "D:/Docker/Builds/ReverseProxy/docker-compose.yml on the dev box (not in git: jc21/nginx-proxy-manager, container reverseproxy-app-1, ports 80, 81, 444, and host 443 mapped to 444, data under D:/Docker/mounted-configs/ReverseProxy)"
  - "D:/Docker/mounted-configs/ReverseProxy/data/nginx/stream/stream.conf and its .bak-* copies (not in git: SNI map, upstreams, listen 444)"
  - "D:/Docker/mounted-configs/ReverseProxy/data/nginx/proxy_host/*.conf and custom/README.md, http.conf (not in git: HTTP proxy hosts on port 80, written by the admin UI)"
  - "D:/Docker/Builds/SegmentationServer/rebuild-and-start.ps1 (not in git: rewrites the segmentation-models block of stream.conf, removes lines it owns, backs up, nginx -t, nginx -s reload, restores the backup on failure; -SkipProxy)"
  - "/etc/nginx/nginx.conf in reverseproxy-app-1 (include /data/nginx/stream/*.conf; include /data/nginx/proxy_host/*.conf), Nginx Proxy Manager 2.17.1, openresty 1.31.8.1"
  - "Read-only checks on the dev box, 2026-12-06: docker exec reverseproxy-app-1 nginx -t, curl.exe --resolve against port 444, the proxy's fallback_error.log"
  - "nginx -t and connection messages reproduced in a throwaway container from the same image with test configurations (2026-12-06)"
---

# Add, change or remove a name on the dev box's reverse proxy safely

Route a public name to a service on the [dev box](../reference/host-layout.md#dev-box), change where a name goes, or
take one away, without breaking the other names the proxy serves.

```{warning}
Untested as a whole: the edit, reload and roll-back steps were **not** run on the live proxy while writing this
page. The read-only checks (`nginx -t`, the `curl.exe` tests) were run on 2026-12-06, and the error messages below
were reproduced in a throwaway container from the same image.
```

The proxy (`reverseproxy-app-1`, Nginx Proxy Manager) is the dev box's single front door: a bad reload takes down
every name it routes, including the IIS host's `websvc.<domain>`. How the names reach it, and which container each
one serves: [Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md). Read
that first.

## Choose the kind of route

| The service | Route | Where you edit |
|---|---|---|
| Holds its own TLS certificate for the name (Identity, segmentation, corrections, galleries) | TLS stream on port 444 (host port 443 reaches it too): the proxy reads the name (SNI) and passes the encrypted connection on | `stream.conf`, by hand (path in step 1 below) |
| Plain HTTP | HTTP proxy host on port 80 | The admin UI only, never the files |

Prefer the stream route: the connection stays encrypted to the service and the certificate is the service's own.
Whether to add more plain-HTTP names is an open question with the site owner; ask before adding one.

Two rules for every change:

- **Segmentation names belong to a script.** `D:\Docker\Builds\SegmentationServer\rebuild-and-start.ps1` rewrites
  the lines between `# BEGIN segmentation-models` and `# END segmentation-models` from its `models.json`. It also
  deletes, anywhere in the file, every map line for a name under `segmentation.<domain>` and every `upstream`
  block whose name starts with `Segmentation` followed by more letters (except `SegmentationDemo`). Change a
  model's name through [Operate the segmentation server](operate-the-segmentation-server.md); give your own
  upstreams other names.
- **Leave names for other machines alone.** The map also routes a few names that are not part of these services.

## Add or change a stream name

1. Back up the file. The copy's name must not end in `.conf`: the proxy loads every `*.conf` in that folder, and a
   second copy of the map fails the test in step 4.

   ```powershell
   $conf = 'D:\Docker\mounted-configs\ReverseProxy\data\nginx\stream\stream.conf'
   Copy-Item $conf "$conf.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
   ```

2. Edit `stream.conf` in an editor that keeps its line endings. Outside the segmentation block, add (or change) one
   line in the `map` and one `upstream`:

   % check: skip nginx configuration, not a command
   ```text
   map $ssl_preread_server_name $backend {
       ...
       newname.<domain>   NewName;
       ...
   }

   upstream NewName {
       server <dev box address>:<host port>;
   }
   ```

   `<host port>` is the HTTPS port the container publishes (`docker ps`). To move a name to another service,
   change only its upstream's `server` line. Copy the address the other upstreams use; don't write it on any page.

3. Make sure the service presents a certificate for the new name. A stream route passes the connection through, so
   the proxy cannot fix a wrong certificate.

4. Test the whole configuration. This only reads:

   ```powershell
   docker exec reverseproxy-app-1 nginx -t
   ```

   ```text
   nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
   nginx: configuration file /etc/nginx/nginx.conf test is successful
   ```

   Anything else: fix the line it names, or put the backup back (Roll back, below). Don't reload.

5. Load it. A reload keeps open connections and changes nothing if the configuration is bad, but only reload after
   step 4 passed:

   ```powershell
   docker exec reverseproxy-app-1 nginx -s reload
   ```

6. Test the name through the proxy from the dev box, before DNS points at it. `--resolve` sends the connection to
   the local port 444 with the new name as SNI, and the certificate is checked:

   ```powershell
   curl.exe -sS -o NUL -w "%{http_code}`n" --resolve newname.<domain>:444:127.0.0.1 https://newname.<domain>:444/
   ```

   Any HTTP status means the route and certificate work. `nginx -t` does **not** catch a map line that names an
   upstream that doesn't exist (a typo); only this test does.

7. Test an existing name the same way (for example the Identity name), so you know the reload broke nothing.
8. Ask the DNS owner to point the name at the dev box, then check from outside the campus network: public DNS
   (`nslookup newname.<domain> 8.8.8.8`) and the same request on port 443 from an off-campus machine.

## Remove a stream name

1. Back up the file (step 1 above).
2. Delete the name's line in the `map`. Delete its `upstream` block too, unless another map line names it.
   Delete the map line first or in the same edit: a map line whose upstream is gone fails at connection time with
   `no port in upstream "<Name>"`, and `nginx -t` does not catch it.
3. Test, reload and check an existing name (steps 4, 5 and 7 above).
4. The removed name now falls through to the map's `default` line and gets a TLS error (`curl: (35) schannel: next
   InitializeSecurityContext failed: SEC_E_ILLEGAL_MESSAGE (0x80090326)`). Ask the DNS owner to remove the record.

## HTTP proxy hosts

HTTP proxy hosts live in the admin UI's database; the files under `data\nginx\proxy_host\` are written from it and
rewritten when the host is saved, so a hand edit there is lost.

1. On the dev box, open `http://localhost:81` and sign in.
2. **Hosts**, **Proxy Hosts**: add, edit or delete the host. Leave its SSL tab empty: TLS names use the stream
   route.
3. The UI tests and reloads by itself. Then run `docker exec reverseproxy-app-1 nginx -t` and test an existing
   name (step 7 above).

Don't add **Streams** in the UI: the port 444 listener is the hand-written `stream.conf`, and a UI stream on the
same port would clash with it.

## Roll back

Put the newest backup back, test, reload:

```powershell
$conf = 'D:\Docker\mounted-configs\ReverseProxy\data\nginx\stream\stream.conf'
$bak = Get-ChildItem "$conf.bak-*" | Sort-Object LastWriteTime | Select-Object -Last 1
Copy-Item $bak.FullName $conf -Force
docker exec reverseproxy-app-1 nginx -t
docker exec reverseproxy-app-1 nginx -s reload
```

Older copies named `stream.conf.bak-before-...` sort by date too; check `$bak.Name` before copying.

## Troubleshooting

The proxy's logs are in `D:\Docker\mounted-configs\ReverseProxy\data\logs\`: stream errors in `fallback_error.log`,
one line per stream connection in `fallback_stream_access.log`.

| Message | Where | Cause | Fix |
|---|---|---|---|
| `[emerg] duplicate upstream "<Name>" in /data/nginx/stream/stream.conf:<line>` | `nginx -t` | Two `upstream` blocks with one name, or a backup copy whose name ends in `.conf` | Rename or merge the block; rename the backup to `stream.conf.bak-<stamp>`. |
| `[emerg] conflicting parameter "<name>" in ...` | `nginx -t` | The same name twice in the `map` | Keep one line. |
| `[emerg] unexpected "}" in ...` | `nginx -t` | A missing `;` on the line before | Add it. |
| `[emerg] invalid port in upstream "<address>:<port>" in ...` | `nginx -t` | A typo in the port | Use the port `docker ps` shows. |
| `[error] ... no port in upstream "<Name>"` | `fallback_error.log`, at connection time | The map names an upstream that does not exist | Fix the map value or add the upstream. |
| `[error] connect() failed (111: Connection refused) while proxying connection` | `fallback_error.log` | The upstream container is down or publishes another port | `docker ps`; start the service or fix the port. |
| `[error] upstream timed out (110: Connection timed out) while proxying connection` | `fallback_error.log` | The upstream address is wrong or the host's firewall drops the port | Check the address and the firewall. |
| `curl: (35) schannel: ... SEC_E_ILLEGAL_MESSAGE (0x80090326)` | `curl.exe` test | The name is not in the map (falls to `default`) | Check the spelling in the map; reload. |
| `curl: (60) ...` or a certificate name mismatch | `curl.exe` test | The service presents a certificate without that name | Fix the service's certificate; the proxy passes it through. |
| A segmentation deploy prints `Proxy: restored ...stream.conf from <backup> after: nginx -t rejected the new stream.conf: ...` | `rebuild-and-start.ps1` | The hand-edited part of the file was already invalid | Fix the hand edit, then re-run the deploy. |
