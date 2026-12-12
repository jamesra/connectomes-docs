---
page-kind: explanation
sources:
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (AddIdentityServer sets no lifetimes or clock skew; AddClientStore<IdentityServerVikingClientStore>)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/IdentityServerVikingClientStore.cs (no client sets a token lifetime; AccessTokenType.Reference for api, correction, segmentation, the galleries, the review site and sbfsem-tools; mvc, Viking and the review-site agents keep the default JWT)"
  - "Duende.IdentityServer.Storage 7.3.2 Client defaults (AccessTokenLifetime 3600 s, IdentityTokenLifetime 300 s, AuthorizationCodeLifetime 300 s, AbsoluteRefreshTokenLifetime 30 days, SlidingRefreshTokenLifetime 15 days) and Duende.IdentityServer 7.3.2 JwtValidationClockSkew (five minutes), from the packages' XML docs"
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (JWT bearer: ValidateLifetime = true, no ClockSkew set; 'JWT authentication failed for gRPC request'; introspection for reference tokens)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/Program.cs (introspection CacheDuration 5 minutes; JWT bearer with no ClockSkew set)"
  - "Microsoft.IdentityModel.Tokens 8.19.2 (TokenValidationParameters.DefaultClockSkew 300 s; IDX10222 and IDX10223 messages)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/VikingLaunchCodeService.cs (CodeLifetime 5 minutes) and CollaboratorOnboardingService.cs (DefaultInviteLifetime 14 days)"
  - "Viking:Servers/IdentityServer/Identity.Configuration/SSL/Certs.cs (a store certificate is used only while NotBefore <= UtcNow <= NotAfter)"
  - "Viking:Servers/certbot/renew-loop.sh (TLS_RENEW_INTERVAL_HOURS default 12; .renewed-at written with date -u)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (Serilog WriteTo.Console() and WriteTo.File() with the default templates)"
  - "nornir:nornir-shared/nornir_shared/files.py (DEFAULT_MTIME_SKEW_TOLERANCE_SEC 2.0, NORNIR_MTIME_SKEW_TOLERANCE_SEC; IsOutdated)"
  - "connectomes-deploy:bootstrap-ubuntu.sh (configures no time service: Ubuntu's default is kept)"
  - "D:/Docker/Builds/ReverseProxy/docker-compose.yml on the dev box (not in git: TZ America/Los_Angeles)"
  - "Read-only checks on the dev box, 2026-12-07: Get-Service w32time (Stopped, Manual), sc.exe qtriggerinfo w32time (domain-joined trigger), w32tm /query /status (0x80070426), HKLM W32Time Parameters (Type NTP, NtpServer time.windows.com,0x9), Get-ScheduledTaskInfo SynchronizeTime and ForceSynchronizeTime (result 0), System log Time-Service events 35 and 37, w32tm /stripchart /computer:time.windows.com /samples:3 /dataonly (about -0.53 s), date -u in a throwaway alpine container and in the Ubuntu WSL distribution (within 1 s of Windows), timedatectl in Ubuntu (synchronized: yes, NTP service: active), docker exec <c> date and the TZ variable of five service containers. The Linux hosts and the IIS host were not checked for this page."
---

# Clock sync on the hosts and what a skewed clock breaks

Which clock each server host and container keeps, how to check it without changing anything, and what fails when
one host's clock drifts away from the others.

Sign-in tokens, TLS certificates, log timelines and Nornir's "is this output up to date?" check all compare a time
written on one machine with the clock of another. When the clocks agree, nobody notices. When one drifts, the
failures look like broken sign-in, broken certificates or a build that redoes or skips work, and nothing in the
message says "clock". The annotations themselves are not at risk: a skewed clock refuses requests, it doesn't write
wrong geometry.

## Who keeps the time on each host

| Host | Time service | Containers on it |
|---|---|---|
| [Dev box](../reference/host-layout.md#dev-box) (Windows) | The Windows Time service, `w32time`, against `time.windows.com`. It is a trigger-start service: it sits **stopped** and the scheduled task `\Microsoft\Windows\Time Synchronization\SynchronizeTime` starts it to sync. | Docker Desktop and the Ubuntu distribution are WSL 2 VMs; they take their clock from Windows. Containers share the VM's kernel clock. |
| Linux hosts (compute host, web host) | Ubuntu's default, `systemd-timesyncd`. [`bootstrap-ubuntu.sh`](../how-to/set-up-server-hosts.md) does not change it. | Share the host kernel's clock. |
| IIS host (Windows) | Not checked for this page. | None. |

A container has no clock of its own. It can only show the time in another zone: every service container on the dev
box runs in UTC except the legacy {term}`reverse proxy`, which sets `TZ: America/Los_Angeles`.

Checked on the dev box on 2026-12-07: Windows was about half a second from `time.windows.com`; the Docker Desktop
VM and the Ubuntu distribution were within a second of Windows; Ubuntu's `timedatectl` reported
`System clock synchronized: yes`.

## Check a clock without changing it

On the dev box, in PowerShell. `/stripchart` asks the time server and prints the offset; it sets nothing:

% check: skip runs on the dev box
```powershell
w32tm /stripchart /computer:time.windows.com /samples:3 /dataonly
Get-ScheduledTask -TaskName SynchronizeTime | Get-ScheduledTaskInfo | Select-Object LastRunTime, LastTaskResult
Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-Time-Service'} -MaxEvents 3 | Select-Object TimeCreated, Id, Message
```

`w32tm /query /status` answers `The following error occurred: The service has not been started. (0x80070426)`
on the dev box. That is normal for a trigger-start service between syncs, not a fault. Event 35 ("The time service
is now synchronizing the system time ...") is the last sync.

Compare the Docker Desktop VM with Windows (the two lines should agree to the second):

% check: skip runs on the dev box
```powershell
[DateTime]::UtcNow.ToString('s'); docker run --rm alpine date -u +%Y-%m-%dT%H:%M:%S
```

On a Linux host:

% check: skip runs on a Linux host
```bash
timedatectl
timedatectl timesync-status
```

`System clock synchronized: yes` and `NTP service: active` are the healthy answer. `timesync-status` shows the
server and the last offset.

## What a skewed clock breaks

The tolerances below come from the code and its libraries; no Viking service sets its own.

| What | Lifetime or tolerance | Whose clock decides | What breaks |
|---|---|---|---|
| JWT access tokens (the Viking client, the management site, the review-site agents) | Valid 1 hour; the receiving service allows 5 minutes of skew | The service that receives the token (gRPC annotation service, Identity's Web API) compared with Identity's clock when it issued the token | A service more than 5 minutes **behind** Identity refuses brand-new tokens as not yet valid. A service ahead refuses tokens early; more than 65 minutes ahead, every token is expired on arrival. |
| Reference access tokens (correction and segmentation services, the galleries, the review site, sbfsem-tools, the `api` client) | Valid 1 hour | Identity only: the receiver asks Identity (introspection), and Identity's Web API caches the answer for 5 minutes | Skew between hosts does not matter. Identity's own clock being wrong shortens or stretches every token. |
| Sign-in codes and identity tokens | 5 minutes | Identity issues; the web application that signs in validates the identity token with 5 minutes of skew | A web application's host more than 5 minutes off from Identity fails sign-in after the password was accepted. |
| Refresh tokens | 30 days at most | Identity only | Nothing between hosts. |
| Viking launch codes, collaborator invitations | 5 minutes, 14 days | Identity only | Nothing between hosts. |
| TLS certificates | Not before / not after | The **client** that connects | A client whose clock is behind refuses a freshly issued certificate; one ahead refuses a certificate about to expire. Identity, when it loads its certificate from the Windows certificate store, also skips any certificate not valid by its own clock. |
| Certificate renewal (`viking-certs`) | Checks every 12 hours | The renewer's host | Renewal runs when the certificate is due by that host's clock. Far ahead renews early (harmless); far behind renews late, and users see an expired certificate. |
| Log timelines | Whatever the skew is | Each host stamps its own lines | Lines from two hosts interleave in the wrong order, so the cause can appear after its effect. |
| Nornir freshness | 2 seconds (`NORNIR_MTIME_SKEW_TOLERANCE_SEC`) | File times from the build host and the NAS | Nornir compares an output's file time with its input's. If the build host and the NAS disagree by more than the tolerance, an output can look out of date (rebuilt for nothing) or up to date (a step skipped). |

So: below a second nothing notices; seconds disturb log timelines and Nornir's file-time checks; five minutes
breaks JWT sign-in between hosts; hours break certificates.

## How the failures show

| What you see | Where | Clock check |
|---|---|---|
| `JWT authentication failed for gRPC request` with `IDX10222: Lifetime validation failed. The token is not yet valid.` | gRPC annotation service log | The service's host is behind Identity's host. |
| `IDX10223: Lifetime validation failed. The token is expired.` on a token that was just issued | Same | The service's host is ahead of Identity's host. |
| `curl: (60) SSL certificate problem: certificate is not yet valid` right after a renewal | Any client | The client's clock is behind. |
| Nornir rebuilds a stage that finished, or skips one after its input changed | Build log | Compare the build host's clock with the NAS: write a file on the share and compare its time with `date`. |

Reading the log line behind a user's report, and turning every time into UTC first, is in
[Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md). Two notes for
timelines:

- `docker logs --timestamps` stamps each line in UTC by the Docker daemon's clock. Use it rather than the service's
  own stamp: Identity's console lines carry only the time of day (the Serilog default), while its files in the log
  folder carry the full date with `+00:00`.
- The dev box's legacy reverse proxy logs in Pacific time (its `TZ`), not UTC.

## Fixing a clock

Fixing a clock changes a host setting, which belongs to the host's owner (on the dev box, its owner; on a Linux
host, its operator). Record the offset you measured and hand it on; a forced resync
(`w32tm /resync`, or restarting `systemd-timesyncd`) jumps the clock, and every token issued in the gap may be
refused once.

<!-- media wanted: a top-to-bottom diagram showing Identity issuing a JWT at 10:00 by its clock, the gRPC annotation service at 09:54 by its clock refusing it as not yet valid, and a second service at 10:02 accepting it; short labels, readable at 768 px. -->
