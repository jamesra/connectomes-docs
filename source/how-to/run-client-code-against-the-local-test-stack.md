---
page-kind: how-to
sources:
  - Viking:Servers/IdentityServer/DevTest/Config.cs
  - Viking:Servers/IdentityServer/DevTest/Dockerfile
  - Viking:Servers/IdentityServer/DevTest/docker-compose.yml
  - Viking:Servers/GrpcAnnotationService/Dockerfile
  - Viking:Servers/GrpcAnnotationService/Startup.cs
  - Viking:Servers/GrpcAnnotationService/docker-compose.test-identity.yml
  - Viking:Servers/GrpcAnnotationService/scripts/Start-AnnotationTestStack.ps1
  - Viking:Servers/GrpcAnnotationService/scripts/Deploy-AnnotationGrpc.ps1
  - Viking:Clients/Viking.Tokens/BearerTokenUtils.cs
  - Viking:Clients/Viking.Tokens/TokenErrorHelper.cs
  - Viking:Clients/Common/IdentityEndpoints.cs
  - Viking:Clients/Viking/WebAnnotation/AnnotationBootstrap.cs
  - Viking:Clients/Viking/Viking/Program.cs
  - Viking:Clients/VikingAU/Program.cs
  - Viking:Clients/WebAnnotationModel.gRPC.Tests/AnnotationStoresTestHost.cs
  - Viking:Clients/WebAnnotationModel.gRPC.Tests/AnnotationStoresSmokeTests.cs
  - Viking:Clients/WebAnnotationModel.gRPC.Tests/TestServerTls.cs
  - Viking:Clients/WebAnnotationModel.gRPC.Tests/TestStackGuard.cs
  - Viking:Clients/WebAnnotationModel.gRPC.Tests/appsettings.json
---

# Run client code against the local test stack

Exercise the gRPC Viking client code (the annotation stores that Viking, Jotunn and {term}`VikingAU` share) against
the throwaway annotation server on your machine, and trust its self-signed certificates the way the code does.

**You can't point the Viking app or VikingAU at the test stack today.** Neither one can sign in to its Identity
server. Run the client code through the test host instead (steps 3 and 4). It builds the same annotation stores the
app builds.

## Why Viking and VikingAU can't sign in to the test stack

The test stack's annotation server accepts tokens only from DevTest Identity: it trusts that issuer and no other
(`docker-compose.test-identity.yml`). A token from the real Identity server gets 401 (`Deploy-AnnotationGrpc.ps1`).
Signing in to DevTest Identity fails in three places:

| Step in the client's sign-in | What the client needs | What DevTest Identity has |
|---|---|---|
| Token request (`VolumeAuthHelper`, `LoginViewModel`) | A client named `Viking` | Only `client`, `ro.viking`, `grpc-annotation` and `mvc` (`Config.cs`). The request gets `invalid_client`, which the client shows as "Authentication configuration error. Please contact support." |
| Rights check (`IdentityApiHelper`) | The Identity WebApi (`/Permissions`, accessible volumes) on port 6001 or under `/webapi/` (`IdentityEndpoints.cs`) | No WebApi |
| Opening the volume | A VikingXML file whose `VolumeToEndpoint` names the server, plus section images and transforms | No volume: the `AnnotationTest` database holds only the seed rows |

The default volume that a dev build of Viking shows at sign-in (`DefaultVolumeUrl` in `Program.cs`) names an
annotation server on `localhost:5011` and the real Identity server. It is not the test stack.

## 1. Start the test stack

Follow [Run the servers locally for development](run-the-servers-locally.md), step 1. It leaves two certificate
files in `%TEMP%`:

| File | Certificate of | Names it is valid for |
|---|---|---|
| `viking-annotation-test-stack.pem` | The gRPC annotation server, `https://localhost:5019` | `localhost`, `127.0.0.1` |
| `viking-identity-test-stack.pem` | DevTest Identity, `https://host.docker.internal:5020` | `host.docker.internal`, `localhost`, `identity-devtest`, `127.0.0.1` |

Each container makes its own certificate the first time it starts and keeps it in a Docker volume, so the files
change only when that volume is deleted.

## 2. Check that both servers answer

Pass each certificate to `curl` with `--cacert`. That trusts the certificate for this one command only:

% check: skip needs the local test stack

```powershell
curl.exe --cacert "$env:TEMP\viking-identity-test-stack.pem" https://host.docker.internal:5020/.well-known/openid-configuration
curl.exe --cacert "$env:TEMP\viking-annotation-test-stack.pem" https://localhost:5019/test-stack
```

The first prints the Identity discovery document. The second must print
`{"testStack":true,"database":"AnnotationTest"}`: only the test stack answers that route.

## 3. Write the client code as a test

`AnnotationStoresTestHost` in `Clients/WebAnnotationModel.gRPC.Tests` composes the annotation stores as Viking and
VikingAU do (`ConfigureAnnotationModel`). It signs in as the DevTest test user, trusts the two pinned certificates,
and binds the process-wide `Store`. Add an NUnit fixture in that project:

```csharp
[TestFixture]
public class MyFeatureTests
{
    private AnnotationStoresTestHost _host;

    [SetUp]
    public async Task SetUp() => _host = await AnnotationStoresTestHost.CreateAsync();

    [TearDown]
    public void TearDown() => _host?.Dispose();

    [Test]
    public async Task SeedStructure_HasItsLabel()
    {
        var structure = await _host.Stores.Structures.GetObjectByID(1, CancellationToken.None);
        Assert.That(structure.Label, Is.EqualTo("seed-1"));
    }
}
```

`AnnotationStoresSmokeTests.cs` shows more: reading the seed rows, creating, moving, linking and deleting through
the stores. Give anything you create a unique label (the smoke test uses a GUID). The database is rebuilt only when
you run the start script again.

## 4. Run it

% check: skip needs the local test stack

```powershell
dotnet test Viking/Clients/WebAnnotationModel.gRPC.Tests/WebAnnotationModel.gRPC.Tests.csproj --filter "FullyQualifiedName~MyFeatureTests"
```

Before the first call, the host checks that the server is the test stack (`TestStackGuard`). The refusals it
prints are listed under Troubleshooting on [Run the servers locally for development](run-the-servers-locally.md).

## Trusting the DevTest certificates in your own code

The code trusts each self-signed certificate by pinning it in code, not by installing it in the Windows certificate
store. No script in the repository installs either one in the store.

- **Pin the file.** `TestServerTls.CreateHandler(TestServerTls.LoadPinnedIdentityCertificate(config))` returns an
  `HttpMessageHandler` that accepts a certificate that validates normally, or one whose hash matches the `.pem`
  file. It refuses any other. Use it for Identity calls (discovery, token). Use `TestServerTls.CreateHandler(config)`
  for the gRPC channel. The paths come from `IdentityServer:CertificatePath` and `GrpcServer:CertificatePath` in the
  test project's `appsettings.json`. An empty path means the `%TEMP%` file.
- **Loopback names need no pinning in the apps.** The gRPC handlers in `AnnotationBootstrap.cs` (Viking, Jotunn) and
  VikingAU accept a certificate that fails validation only when the host is `localhost`, `127.0.0.1` or `::1`.
  `host.docker.internal` is not on that list, and the Identity sign-in code has no such exception.
- **Inside the annotation container**, `SSL_CERT_FILE` points at the DevTest certificate (from the shared
  `identity-devtest-certs` volume), so the server trusts that issuer and nothing else.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `schannel: SEC_E_UNTRUSTED_ROOT (0x80090325) - The certificate chain was issued by an authority that is not trusted.` (curl) | `--cacert` is missing or names the other server's file | Use `viking-identity-test-stack.pem` for port 5020 and `viking-annotation-test-stack.pem` for 5019 |
| `{"error":"invalid_client"}` from `/connect/token`, or "Authentication configuration error. Please contact support." in Viking or VikingAU | The client ID is not one DevTest Identity knows (Viking and VikingAU sign in as `Viking`) | Sign in through `AnnotationStoresTestHost`, which uses the `IdentityClient` settings in `appsettings.json` |
| HTTP 404 from `https://host.docker.internal:5020/Permissions` | DevTest Identity has no WebApi | No fix on the test stack. Rights checks can't be tested locally |
| The TLS handshake fails in a test after the stack was rebuilt | The `.pem` in `%TEMP%` is older than the container's certificate | Run `Start-AnnotationTestStack.ps1` again. It copies both certificates afresh |
