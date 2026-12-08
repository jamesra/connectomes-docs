---
page-kind: explanation
sources:
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - "Viking:Servers/GrpcAnnotationService/scripts/Deploy-AnnotationGrpc.ps1 (project viking-annotation-<db>, ports from 5011 skipping 5019 and 5020, GRPC_ANNOTATION_ENV_FILE, DOCKER_CERTS_DIR and STACK_RUN_DIR it sets)"
  - "Viking:Servers/GrpcAnnotationService/scripts/Start-AnnotationTestStack.ps1 (project annotation-test-stack since b39912e1 (viking-annotation-test briefly from 64614538b), viking-annotation before; port 5019, image viking-annotation:test-stack)"
  - "Viking:Servers/IdentityServer/DevTest/docker-compose.yml (name: annotation-test-stack)"
  - "Viking:deploy/stacks.psd1 (viking-annotation: Required keys, HealthUrl, Ports 5011)"
  - Viking:deploy/examples/example.viking-annotation.run.env
  - "Viking:Servers/proxy/docker-compose.yml and templates/stream.conf.template (VIKING_UPSTREAM_ANNOTATION, default host.docker.internal:5011)"
  - "Viking:Clients/VikingAU/Program.cs (LoadAndParseVolumeXmlAsync: the endpoint comes from VolumeToEndpoint; no override option)"
  - "Viking:Clients/VolumeModel/Volume.cs (the Volume path attribute sets where sections and .stos files are read)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Volume path attribute is absolute; VolumeToEndpoint names the WCF service; read 2026-12-06)"
  - "connectomes-deploy:lib/StackLib.ps1 (compose project = stack name unless the registry sets ComposeProject)"
  - "Read-only checks on the dev box, 2026-12-06: docker ps -a, docker compose ls, docker image ls, docker inspect (Created, Image) of both RC containers; public DNS for annotation.connectomes.pitt.edu at 8.8.8.8"
---

# How the dev box's gRPC annotation projects differ from the web host's `viking-annotation` stack

The same gRPC annotation service runs in two very different deploys: one compose project per volume on the
[dev box](../reference/host-layout.md#dev-box), and one `stack.ps1` stack per web host. This page explains how they
differ and what moving one would change, so you know which one a command touches before you run it. It moves
nothing.

Both run the same image, built from the same compose file
(`Servers/GrpcAnnotationService/docker-compose.yml` in Viking `dev`), and both read and write a volume's
annotation database: traced cells, synapses and links. What differs is everything around the image.

## Side by side

| | Dev box (RC1, RC2) | Web host (`viking-annotation` stack) |
|---|---|---|
| Started by | `Deploy-AnnotationGrpc.ps1 -Database <VOL>` | `stack.ps1 viking-annotation up` |
| Compose project | `viking-annotation-<vol>`, one per database | `viking-annotation`, one per host |
| Databases | One per project; add more projects for more volumes | One: the run env's single connection string |
| Host port | The first free port from 5011 (RC1 5011, RC2 5013) | 5011 (`GRPC_ANNOTATION_HTTPS_PORT`) |
| Reached at | `https://localhost:<port>/` on the dev box only; no proxy route | `https://annotation.<domain>/` through `viking-proxy` on 443 |
| Certificate | The image's self-signed one (no files under `D:\Docker\Certs` for it) | The shared `viking-certs` certificate |
| Settings | `D:\Docker\Builds\GrpcAnnotationService\<VOL>.env`, all keys in one file, plus `Run\_host\host.env` | `Run/viking-annotation/viking-annotation.run.env`, `host.env`, and the secret in `Run/_host/secrets/secrets.env` |
| Token issuer | The working Identity (`https://identity.codepharm.net:5001/`), from the env file | `VIKING_IDENTITY_URL` in `host.env`, default `https://identity.<domain>/` |
| Image | `viking-annotation:latest`, built on the dev box from the checkout as it is | Built on the host the same way; the image is not published on {term}`GHCR` |
| Health check | `Deploy-AnnotationGrpc.ps1 -Status` | `stack.ps1 viking-annotation status` |
| Who uses it | VikingAU: remaps and headless position refreshes | Meant for the gRPC Viking client, which is not released; nobody today |

The released Viking uses neither: it saves through the WCF annotation server on the IIS host. Running the dev box
projects: [Operate the dev box's gRPC annotation services](../how-to/operate-the-dev-boxs-grpc-annotation-services.md).
Running stacks: [Deploy and update stacks](../how-to/deploy-and-update-stacks.md).

## Why the dev box runs one project per volume

VikingAU works on one volume at a time, and each VikingXML names one annotation endpoint. A project per database
lets a remap on RC2 restart or redeploy without touching RC1, and a new volume gets its own port without editing
anyone else's settings
([Set up a gRPC annotation service for a new or WCF-only volume](../how-to/set-up-a-grpc-annotation-service-for-a-new-volume.md)).
The stack registry has no such loop: one stack name, one run env, one connection string.

## Why VikingAU reaches a dev box project through a local copy of the VikingXML

VikingAU on `dev` talks only to a gRPC annotation server, and takes that server from the `Endpoint` attribute of the
VikingXML's `VolumeToEndpoint` element. RC1's and RC2's published VikingXML name the WCF service on the IIS host,
which the released Viking uses. VikingAU has no option to override the endpoint, so it is given a copy of the file
in which only `Endpoint` names the dev box service
([Point VikingAU at a dev box gRPC annotation service safely](../how-to/point-vikingau-at-a-dev-box-grpc-annotation-service.md)).
Everything else stays as published:

- **Tiles, sections and `.stos` files** are read from the address in the `<Volume path="...">` attribute, which is
  absolute in RC1's file. VikingAU therefore uses the same registration as everyone else.
- **Sign-in** still goes to the Identity server and the permissions address (`IdentityApi`) the file names. The dev
  box services accept tokens from the same issuer (`VIKING_IDENTITY_URL` in their env files), so no
  `--identity-server-url` is needed.
- **The volume name** stays the same, so the Review-rights check and VikingAU's cache folder are the volume's own.

Nothing is changed on the published file or on the IIS host. Annotators keep working through WCF; both paths reach
the same database.

## Three things that catch people out

**The image tag is shared, the build is not.** Every dev box project names `viking-annotation:latest`, but a
container keeps the image it was created from. On 2026-12-06 RC1's container dated from 2026-11-18 and ran an
image that no longer carried the tag, while RC2's (2026-11-19) ran the current `latest`. The two can therefore run
different builds against their databases until each is recreated. Check before comparing behaviour:
`docker inspect <container> --format '{{.Created}} {{.Image}}'`.

**The test stack's project name.** `Start-AnnotationTestStack.ps1` runs the {term}`test stack` (image
`viking-annotation:test-stack`, port 5019, database `AnnotationTest`) as compose project `annotation-test-stack`. If
`docker compose ls` on a dev box shows the test stack's containers under `viking-annotation` (the name `stack.ps1`
gives the web host's stack), run the script once: it moves them. Until then a `stack.ps1 viking-annotation` command
on the dev box would act on the test stack's containers. Its default port 5011 is RC1's in any case: don't
run the stack on the dev box.

**No schema step travels with a deploy.** Neither deploy changes the database. A build that needs a newer schema
fails on the first call that needs it: [Check a volume's annotation schema version before publishing
it](../how-to/check-a-volumes-annotation-schema-version-before-publishing-it.md).

## What moving a volume's service to the web host would change

Not planned as a one-for-one move ([Move a dev box service to its stack](../how-to/move-a-dev-box-service-to-its-stack.md),
"Other services"). If it were done, for one volume:

| What | Changes to |
|---|---|
| Endpoint in every VikingXML copy VikingAU uses | `https://annotation.<domain>/` instead of `https://localhost:<port>/`. Copies made for the dev box stop working. |
| Who can reach it | Anyone the web host's proxy and firewall let in, not only someone at the dev box. Writes to traced cells then come through a public-facing host, so rights in Identity carry all the protection. |
| Sign-in | Tokens from the web host's issuer. On 2026-12-06 the Pitt Identity is a placeholder for network tests, so VikingAU users could not sign in for real until a working Identity serves that name. |
| Certificate | A trusted certificate; VikingAU no longer meets the self-signed one. |
| Other volumes | Only one database per stack: RC1 and RC2 together would need a second stack entry or host, or both would stay on the dev box. |
| SQL access | The web host connects to the annotation SQL Server with its own login (SQL Server accepts the web host and the IIS host; [Ports and remote access](../reference/ports-and-remote-access.md)). |
| Updates | `stack.ps1` builds or pulls the image and can pin it ([Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md)); the dev box builds whatever its checkout holds. |

On 2026-12-06 `annotation.connectomes.pitt.edu` had no public DNS record (checked at 8.8.8.8 from the dev box), so
no client reaches a web-host annotation service by that name yet. Whether the stack runs on the web host was not
checked for this page.
