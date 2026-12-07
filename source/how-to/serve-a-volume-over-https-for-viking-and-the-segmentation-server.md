---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Common/ConditionalGet.cs (If-Modified-Since from the server's Last-Modified; 304 = current, 404 or 410 = gone, anything else = failed; HasValidator: Last-Modified or ETag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Threading/TileRevalidationQueue.cs (cached tiles rechecked with If-Modified-Since; a host with no Last-Modified or ETag is not rechecked; paused after 5 failures in a row; 404 deletes the cached tile)"
  - "Viking-Net4.8:Clients/VolumeModel/TilesToSectionMapping.cs (.mosaic fetched conditionally)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (VikingXML and StosGroup zips fetched with plain GETs)"
  - "Viking-Net4.8:Clients/Common/HttpClientFactory.cs (User-Agent Viking/<version> [feature]; no Accept-Encoding)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/tile_source.py (_http_get: urllib GET, 30 s timeout, 404 = a hole drawn black, any other error hands the cell to the client; VikingXML re-read every 3600 s)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/user_agent.py (User-Agent Sam2Seg/<version>)"
  - "image:nginx:stable-alpine (nginx 1.30), 2026-12-06: the configuration below served a copy of the Nornir tutorial volume in a --rm container with a throwaway self-signed certificate; curl showed the headers below; a copy of the segmentation server's _http_get read the VikingXML and a tile, got None for a missing tile, and failed with CERTIFICATE_VERIFY_FAILED when the certificate was not trusted"
---

# Serve a volume over HTTPS with the headers Viking and the segmentation server need

Set up a static web server for published volumes so that Viking and the segmentation server can read them, and
notice when a file changes.

Viking keeps copies of every `.mosaic` file and tile on the annotator's computer, and asks the server whether each
copy is still current. If the server answers wrongly, an annotator can keep tracing on an old mosaic or tile after
a rebuild: the tissue no longer matches the annotations drawn on it. The segmentation server reads the same tiles to
propose outlines, so it must see the same images Viking shows.

What to copy to the server is on [Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md);
pointing Viking and Identity at a new address is on
[Move a volume to new web hosting](move-a-volume-to-new-web-hosting.md). This page is the server itself.

## What the readers need

| Server behaviour | Viking | Segmentation server |
|---|---|---|
| HTTPS with a certificate from a public authority, TLS 1.2 or 1.3 | Checks the certificate | Checks the certificate |
| `Last-Modified` on every file | Sends it back as `If-Modified-Since` for `.mosaic` files and tiles; without it, cached tiles are never rechecked | Not used |
| `304 Not Modified` only when `If-Modified-Since` equals the file's date | A file put back with an older date is then still sent again | Not used |
| `404` for a file that is not there | Marks the tile missing and deletes its cached copy | Draws the missing tile black |
| Any other error status, or a login page | Counts a failure; after 5 in a row it stops rechecking tiles for the session | Hands the request back to Viking |
| `Cache-Control: no-cache` | Not needed by Viking itself; stops a proxy or browser in between from serving an old copy | Same |
| Content types | Not checked | Not checked |
| CORS headers | Not needed: Viking is not a browser | Not needed: not a browser |
| Requests with user agent `Viking/<version>` or `Sam2Seg/<version>` allowed | Needed | Needed |

Neither reader asks for compressed responses, and the tiles are already compressed images, so leave compression
alone. Content types and CORS matter only to a browser; the configuration sets the types so a VikingXML opens
readably in one.

## 1. Write the configuration

Save as `volumes.conf` in the server's `conf.d` folder. Volumes sit in `/srv/volumes/<Volume>/`, and each is read at
`https://<image server>/<Volume>/`.

% check: skip nginx configuration; tested in an nginx:stable-alpine container (see sources)
```nginx
server {
    listen 80;
    server_name _;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name _;

    ssl_certificate     /etc/nginx/certs/fullchain.pem;
    ssl_certificate_key /etc/nginx/certs/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;

    root /srv/volumes;
    autoindex off;

    # Last-Modified is the file's time; answer 304 only to that exact date (nginx's default, stated here
    # so nobody changes it): a file put back with an older time is then still sent again.
    if_modified_since exact;

    # Viking and the segmentation server keep their own copies and ask again with If-Modified-Since;
    # no-cache makes any proxy or browser cache in between ask too, instead of serving an old copy.
    add_header Cache-Control "no-cache" always;

    # The build's own files are never served, even when this root is the build folder.
    location ~ (^|/)(VolumeData\.|logs/) {
        return 404;
    }

    # Types nginx's mime.types does not know; files of other types keep nginx's own (png, jpg, zip).
    location ~* \.VikingXML$ {
        default_type application/xml;
    }
    location ~* \.(mosaic|stos)$ {
        default_type text/plain;
    }
}
```

`Last-Modified` and `ETag` are on by default for static files; do not turn them off. Do not put the volumes behind a
login: neither reader can answer one.

Put the certificate files where `ssl_certificate` and `ssl_certificate_key` point. The name in the certificate must
be the name in the VikingXML `path`.

## 2. Check the configuration and reload

```bash
nginx -t && nginx -s reload
```

## 3. Check the headers

From a computer that reaches the server the way annotators do, with `B` the volume's address:

```bash
B=https://<image server>/MyVolume
M=$B/TEM/0695/TEM/Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic
curl -s -o /dev/null -D - "$M"
LM=$(curl -sI "$M" | grep -i '^last-modified' | cut -d' ' -f2- | tr -d '\r')
curl -s -o /dev/null -D - -H "If-Modified-Since: $LM" "$M"
curl -s -o /dev/null -D - -H "If-Modified-Since: Tue, 01 Jan 2030 00:00:00 GMT" "$M"
curl -s -o /dev/null -D - "$B/TEM/0695/TEM/Quantized/Tileset/001/Quantized_X999_Y999.png"
```

Use a `.mosaic` path from your volume (the publish check script lists them). On the tutorial volume the four
answers were, in part:

```text
HTTP/1.1 200 OK
Content-Type: text/plain
Last-Modified: Mon, 07 Dec 2026 02:22:53 GMT
Cache-Control: no-cache

HTTP/1.1 304 Not Modified
Last-Modified: Mon, 07 Dec 2026 02:22:53 GMT

HTTP/1.1 200 OK
Content-Type: text/plain
Last-Modified: Mon, 07 Dec 2026 02:22:53 GMT

HTTP/1.1 404 Not Found
```

The third answer must be `200`: a server that answers `304` to a later date hides a file put back with an older
time. Then check every file the VikingXML names with the script on
[Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md), step 3.

## Rehearse in a throwaway container

Try the configuration on a copy of a small volume before changing a real server, for example a small
volume you built yourself. In a folder `T` with `volumes.conf`, the volume in
`volume`, and a self-signed test certificate in `certs` (`openssl req -x509 -newkey rsa:2048 -nodes -keyout
certs/privkey.pem -out certs/fullchain.pem -days 2 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost"`):

```powershell
docker run --rm -d --name volumes-https-test -p 8443:443 `
  -v "${T}\volumes.conf:/etc/nginx/conf.d/default.conf:ro" -v "${T}\certs:/etc/nginx/certs:ro" `
  -v "${T}\volume:/srv/volumes/volume:ro" nginx:stable-alpine
docker exec volumes-https-test nginx -t
curl.exe -sk -o NUL -D - https://localhost:8443/volume/Mosaic.VikingXML
docker stop volumes-https-test
```

`-k` tells curl to accept the self-signed certificate. Viking and the segmentation server will not: use the test
certificate only for the rehearsal.

## If a browser page must read the tiles

A web page on another site that reads tiles with JavaScript needs CORS headers; an `<img>` tag does not. Add these
two lines next to `Cache-Control`, only if such a page exists:

% check: skip nginx configuration lines
```nginx
add_header Access-Control-Allow-Origin "*" always;
add_header Access-Control-Expose-Headers "Last-Modified" always;
```

`*` lets any site read the volume, which is right only for a published volume. Name the page's own origin instead
for an unpublished one.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| Segmentation server log: `certificate verify failed: self-signed certificate` (or `unable to get local issuer certificate`) | The certificate is self-signed, or the server sends the certificate without its chain. | Use a certificate from a public authority, and point `ssl_certificate` at the full chain (`fullchain.pem`). |
| Viking cannot open the VikingXML over `https`, but a browser can | The browser trusts a certificate Windows does not, or the name in the certificate differs from the URL. | Open the URL in Edge on the annotator's computer; fix the certificate or the name. |
| Annotators keep seeing an old mosaic or tile after a correct publish | A proxy or CDN in front of the server serves its own copy, or the server answers `304` to later dates. | Check step 3 through the proxy; keep `Cache-Control: no-cache` and `if_modified_since exact`. |
| Step 3's second answer is `200`, not `304` | The server sends no `Last-Modified`, or the file changed between the two requests. | Check that the first answer has `Last-Modified`; run it again. |
| A missing tile answers `403` or `200` with a web page | An error page or login answers instead of `404`. | Let missing files answer `404`; remove the login from the volume folders. |
| Every request answers `403 Forbidden` from a bot filter | A user-agent rule blocks `Viking/...` or `Sam2Seg/...`. | Allow both user agents. |
| `curl` shows `Location: https://<name>/...` without the port | `$host` carries no port; normal in a rehearsal on port 8443. | Nothing; on port 443 the address is right. |
