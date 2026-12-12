---
page-kind: how-to
sources:
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:deploy/Install-IisCertificate.ps1
  - Viking:deploy/examples/example.viking-iis.run.env
  - Viking:deploy/stacks.psd1
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:Documentation/source/deployment/tls.rst
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/web.config
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/webText.config
  - Viking-Net4.8:Servers/AnnotationService/DeployProduction.cmd
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:lib/DockerHostCerts.ps1
  - "Microsoft Learn: X509FindType enumeration (FindBySubjectName matches any subject containing the value; FindBySerialNumber)"
---

# Install and renew the IIS certificate

Put the renewed TLS certificate on the IIS host, point the `websvc.<domain>` https binding at it, and keep the {term}`WCF`
annotation server's `serviceCertificate` setting matched to it.

The IIS host serves what the Viking client opens: the WCF annotation server (where every traced location and link
is saved), OData, export and the tiles. The proxy passes `websvc.<domain>` straight through to IIS, so IIS presents
its own copy of the certificate. When that copy expires, or the annotation server can't find it, Viking can't load
or save annotations for any volume.

```{important}
Nothing renews the IIS copy by itself. The `viking-certs` renewer on the web host renews the certificate when fewer
than 30 days are left, but the IIS host only gets the new one when someone pushes it (step 3). Do it after each
renewal.

Steps 1, 2 and 5 are **read-only**. Steps 3 and 4 change IIS and the certificate store and are **untested** as
written here: they follow `Deploy-VikingIis.ps1`, `Install-IisCertificate.ps1` and `stack.ps1` (see `sources:`).
Report what happens to the Docs session so the page can be fixed.
```

Every command on the IIS host runs in PowerShell 7 as administrator, in the Viking checkout
(`VIKING_REPO_ROOT_HOST` in `host.env`). Below, `<root>` is the host's stack root
([Host layout](../reference/host-layout.md)), `<name>` is `TLS_CERT_NAME` from `host.env`, and `websvc.<domain>` is
`VIKING_HOSTNAME_WEBSVC`.

## 1. See which certificate IIS serves now (read-only)

From any machine, outside the campus network if you can (that is what annotators see):

% check: skip needs the live websvc address
```powershell
$h = 'websvc.<domain>'
$tcp = [Net.Sockets.TcpClient]::new($h, 443)
$ssl = [Net.Security.SslStream]::new($tcp.GetStream(), $false, { $true })
$ssl.AuthenticateAsClient($h)
[Security.Cryptography.X509Certificates.X509Certificate2]::new($ssl.RemoteCertificate) |
  Select-Object Subject, SerialNumber, NotAfter
$ssl.Dispose(); $tcp.Dispose()
```

`NotAfter` is the expiry date. Under 30 days left means the web host has a newer certificate waiting to be pushed
(or its renewal failed: [Troubleshoot the server hosts](troubleshoot-server-hosts.md), "Certificates and DNS").

On the IIS host, the bindings and the certificates in the machine store:

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
Get-WebBinding -Protocol https | Select-Object bindingInformation, certificateHash
Get-ChildItem Cert:\LocalMachine\My | Select-Object Subject, Thumbprint, SerialNumber, NotAfter
```

Each https binding's `certificateHash` is the thumbprint of one certificate in the list. More than one certificate
with the same `Subject` is a problem for the annotation server (step 2).

## 2. See how the annotation server finds its certificate (read-only)

The WCF annotation server finds its service certificate in `LocalMachine\My` by the `serviceCertificate` element
of its `web.config`. The deploy never overwrites that file, so the server's copy decides, not the repository's
([How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)). Print only the
`serviceCertificate` attributes; the rest of the file holds secrets:

% check: skip runs on the IIS host
```powershell
$svc = 'C:\Services'   # VIKING_IIS_DEPLOY_ROOT as a local path
$files = "$svc\Release\AnnotationService\web*.config", "$svc\Debug\AnnotationService\web*.config"
Get-ChildItem $files -ErrorAction SilentlyContinue |
  ForEach-Object {
    $f = $_.FullName; [xml]$x = Get-Content $f
    $x.SelectNodes('//serviceCertificate') | ForEach-Object {
      [pscustomobject]@{ File = $f; FindType = $_.x509FindType; FindValue = $_.findValue } }
  }
```

What a renewal needs depends on `FindType`:

- **`FindBySubjectName`:** nothing in `web.config`. Exactly one certificate in `LocalMachine\My` may have a subject
  containing `FindValue`: WCF matches any subject that contains it, and two matches fail. The old certificate must
  be removed (step 3 does this with `-RemoveOld`).
- **`FindBySerialNumber`:** `FindValue` must be the new certificate's serial number (step 4). Every renewal
  changes it.

The repository's `web.config` uses `FindBySubjectName`; `webText.config` and older setups use
`FindBySerialNumber`. Check what your server has.

## 3. Install the new certificate (changes IIS; untested)

### Dry run first

Copy `<root>/Certs/<name>/cert.pfx` from the web host to `<root>\Certs\<name>\` on the IIS host by hand (for
example with `scp`). Don't use `stack.ps1 certs push` for this: it copies the folder **and installs it at once**
(it runs `certs install-iis` on the IIS host), so there is no dry run. Then let the installer read the PFX and say
what it would do. With `-WhatIf` it imports nothing, binds nothing and removes nothing:

% check: skip runs on the IIS host
```powershell
.\deploy\Install-IisCertificate.ps1 -PfxPath <root>\Certs\<name>\cert.pfx -HostHeader websvc.<domain> -RemoveOld -WhatIf
```

Check the first line, `PFX: <subject>  thumbprint ...  serial ...  expires ...`: the expiry is later than the one
from step 1. A warning `websvc.<domain> is not in the certificate's names (...)` means the wrong PFX; stop. The
`What if:` lines list the binding it would rebind and the old certificate it would remove.

### Install

Run the wrapper, which passes `-RemoveOld` for you:

% check: skip runs on the IIS host
```powershell
$env:VIKING_HOSTNAME_WEBSVC = 'websvc.<domain>'
.\deploy\Deploy-VikingIis.ps1 -Action Certificate -PfxPath <root>\Certs\<name>\cert.pfx
```

It imports the PFX into `LocalMachine\My`, points the https binding for `websvc.<domain>` (or the catch-all
`*:443:` binding when there is none for that name) at it, removes the previous certificate and any other one with
the same subject once no binding uses it, and prints the new serial number on its last line.

```{warning}
`stack.ps1 certs push` and `stack.ps1 certs install-iis` call the installer **without** `-RemoveOld`. The old
certificate then stays beside the new one, and an annotation server that uses `FindBySubjectName` fails on every
request (troubleshooting table). After either of them, run the `Deploy-VikingIis.ps1 -Action Certificate` line
above as well, or check step 1 for duplicate subjects.
```

## 4. Update the serial number (only for `FindBySerialNumber`; changes IIS; untested)

Skip this step when step 2 showed `FindBySubjectName`.

1. Copy the serial from the installer's last line:
   `If AnnotationService web.config uses <serviceCertificate x509FindType="FindBySerialNumber">, set findValue="<serial>" and recycle its pool.`
2. Back up the server's `web.config` (and `webText.config` if step 2 listed it) to encrypted storage; it holds
   connection strings.
3. In each file step 2 listed, set `findValue` of the `FindBySerialNumber` elements to the new serial. Edit by
   hand in an editor; don't print the file.
4. Recycle the annotation server's application pool (IIS Manager, **Application Pools**, the pool of
   `/<volume>/Annotation`, **Recycle**). This interrupts saves on every volume that uses the pool for a few
   seconds.

## 5. Check (read-only)

1. Step 1 again: `NotAfter` and `SerialNumber` are the new ones, and only one certificate per subject is left.
2. `https://websvc.<domain>/<volume>/Annotation/Service.svc` answers 200 with the WCF service page.
3. `https://websvc.<domain>/<volume>/OData/Scale()` answers with the volume's scale.
4. Open a volume in Viking and move one annotation, then move it back; the save goes through the annotation server
   and its certificate ([Check the services each day](check-the-services-each-day.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Run this script as Administrator.` | PowerShell not elevated. | Start PowerShell 7 as administrator. |
| `PFX not found: <path>` | The PFX was not copied to the IIS host, or `TLS_CERT_NAME` differs. | Step 3, copy it; check `<name>`. |
| `PfxPath is not set. Pass -PfxPath or set VIKING_IIS_PFX_PATH in the viking-iis run env.` | No `-PfxPath` and no run env. | Pass `-PfxPath` as in step 3. |
| `VIKING_HOSTNAME_WEBSVC is not set. Pass -VIKING_HOSTNAME_WEBSVC or set VIKING_HOSTNAME_WEBSVC in the viking-iis run env.` | The wrapper reads the host name only from the environment; the suggested `-VIKING_HOSTNAME_WEBSVC` parameter does not exist. | Set `$env:VIKING_HOSTNAME_WEBSVC` first, as in step 3. |
| `<host> is not in the certificate's names (...)` | The PFX is for other names. | Use the PFX from the web host's `Certs/<name>/`; see [TLS](../reference/viking/server/deployment/tls.rst) for `TLS_HOSTNAMES`. |
| `No https binding for <host> or *:443:. Re-run with -CreateBinding.` | IIS has no https binding to rebind. | First install only: `Install-IisCertificate.ps1 ... -CreateBinding`. |
| HTTP 500 on every `Service.svc`; the event log or a Debug app shows `Found multiple X.509 certificates using the following search criteria` | `FindBySubjectName`, and the old certificate is still in `LocalMachine\My`. | Step 3, `Deploy-VikingIis.ps1 -Action Certificate` (removes it). |
| HTTP 500 on `Service.svc` with `Cannot find the X.509 certificate using the following search criteria` | `FindBySerialNumber` still names the old serial, or the subject changed. | Step 4. |
| Viking or a browser says the certificate expired, but the web host's is new | The IIS host never got the renewed certificate. | Step 3. |
