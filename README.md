# Cogneris Document AI quickstart

This repository is the canonical first-result path for the public Cogneris
Document AI API: TypeScript, Python, C#/.NET, Java, the `cogneris` CLI, and
Postman. All of them are built from
[`openapi/cogneris-openapi.yaml`](openapi/cogneris-openapi.yaml),
OpenAPI contract version `2026-10-30`.

The full documentation lives at [docs.cogneris.ai](https://docs.cogneris.ai/):
start with [Build with Cogneris](https://docs.cogneris.ai/docs/developers) and
the [API reference](https://docs.cogneris.ai/docs/api). To work from the AI
assistant in your editor instead, see
[Integrate from your editor with the MCP server](#integrate-from-your-editor-with-the-mcp-server).

For WhatsApp consent and delivery outcomes on the generated Portal API, see
[Portal magic links](docs/portal-magic-links.md).

## License

The SDKs, CLI, examples, documentation, and distributed artifacts in this
repository are licensed under the [Apache License 2.0](LICENSE). Copyright
2026 COGNERIS,INC. See [NOTICE](NOTICE) for scope and attribution. This license
does not grant rights to Cogneris trademarks or logos, access to Cogneris
services, or Cogneris backend code.

## Before you start

The TypeScript SDK and CLI require Node.js `>=20.0.0` for built-in `File`,
`fetch`, and multipart support; use npm 9+ to install the local tarballs. The
Python SDK requires Python `>=3.9,<4.0`. Installing an existing wheel with pip
and running the Python SDK does not require Node.js, npm, or uv. The C# package
`Cogneris.DocumentAI` targets `net8.0` and requires .NET 8. The Java package
`ai.cogneris:cogneris-document-ai-sdk` requires Java 17.

For building from this checkout and running its verification commands, use
Node.js 24 (the CI version), npm 10+, Python 3.12, .NET 8, a full JDK 17 with
`javac`, and `uv`/`uvx` on `PATH`.
The pinned TypeScript generator requires at least Node.js 22.18.0, which is
separate from the installed packages' runtime minimum. Use Python 3.12 for
generation/CI; the Python package is also tested on 3.9–3.14. `npm ci` installs
the pinned TypeScript compiler/generator; `uv build` obtains the declared wheel
build backend, and `uvx` obtains the pinned Python generator and formatter.
The setup commands below use uv for virtual environments and wheel installation;
it is a build/setup tool, not a Python SDK runtime dependency.
The pinned `jdk4py` Java 17 runtime can run the OpenAPI generator and provides
the local runtime fallback, but it is not a full compiler JDK on this host; use
a full JDK 17 to compile the Java SDK or an application.

Use a tenant-scoped API key and select exactly `us` and `eu` as the region. The
SDK examples and CLI read credentials only from `COGNERIS_API_KEY`; they never
accept the key as an argument. `COGNERIS_REGION` defaults to `eu`, the region
new tenants are created in; set it to `us` only for a tenant hosted in the US.
The CLI accepts `xtkt_live_` (production) and `xtkt_test_` (sandbox). Both require
a non-empty suffix with visible ASCII characters, without whitespace or control
characters. The key selects the application environment; the region is separate.

```bash
export COGNERIS_API_KEY='xtkt_live_...'
export COGNERIS_REGION='eu' # or us, for a US-hosted tenant
```

The region maps to `https://api-eu.cogneris.ai` or
`https://api-us.cogneris.ai`. An API key works only in the region of the tenant
that created it. Do not log the key, file contents, extracted
fields, input/output references, or raw response bodies. The examples print
only controlled status summaries and identifiers.

## Package availability

The TypeScript SDK [@cogneris-ai/document-ai-sdk 1.0.0](https://www.npmjs.com/package/@cogneris-ai/document-ai-sdk/v/1.0.0)
and CLI [@cogneris-ai/document-ai-cli 1.0.0](https://www.npmjs.com/package/@cogneris-ai/document-ai-cli/v/1.0.0)
are available on npm. Install them in your consumer project with Node.js
>=20.0.0:

```bash
npm install @cogneris-ai/document-ai-sdk@1.0.0 @cogneris-ai/document-ai-cli@1.0.0
```

The Java SDK [ai.cogneris:cogneris-document-ai-sdk:0.1.0](https://repo.maven.apache.org/maven2/ai/cogneris/cogneris-document-ai-sdk/0.1.0/)
is available on Maven Central. Its public binary, POM, sources, and Javadoc
matched the approved artifacts, and all four PGP signatures were verified.
All nineteen Java 17 consumer tests passed against a clean public installation
on 2026-09-21. Add this dependency to your Maven project:

```xml
<dependency>
  <groupId>ai.cogneris</groupId>
  <artifactId>cogneris-document-ai-sdk</artifactId>
  <version>0.1.0</version>
</dependency>
```

The Python SDK [cogneris-document-ai-sdk 1.0.0](https://pypi.org/project/cogneris-document-ai-sdk/1.0.0/)
is available on PyPI for Python 3.9 and later, up to but excluding Python 4:

```bash
python -m pip install cogneris-document-ai-sdk==1.0.0
```

The C# SDK [Cogneris.DocumentAI 0.1.0](https://www.nuget.org/packages/Cogneris.DocumentAI/0.1.0)
is available on NuGet.org. Its public package was installed and passed all nine
.NET 8 consumer checks on 2026-09-21. The local NuGet instructions below remain
an alternative for inspecting owner-provided artifacts. No repository workflow
publishes to NuGet or Maven Central.

On 2026-09-25, fresh consumer directories successfully installed the npm SDK/CLI
0.1.0, the PyPI SDK 0.1.0, and the NuGet package 0.1.0. The NuGet restore used
a .NET 10 consumer because this host has only the .NET 10 SDK. The Java 17
consumer result above remains the latest Java install evidence; a Java runtime
was unavailable for a repeat install on this host.

The committed source and the local build instructions below use version
`1.0.0`, generated from OpenAPI contract `2026-10-30`. The
[release workflow record](RELEASING.md) tracks npm and PyPI publication. NuGet
and Maven Central currently provide version `0.1.0`. Version `1.0.0` uses
`DocumentJobStatus` for job submission status. See [VERSIONING.md](VERSIONING.md)
for the migration from `DocumentJobSubmitStatus` and compatibility details.

## Install local release artifacts

Local installation remains available for inspecting release artifacts.
Choose explicit checkout, release-artifact, and consumer directories. Use
absolute paths so later commands cannot accidentally resolve against a
different working directory:

```bash
export COGNERIS_CHECKOUT=/absolute/path/to/cogneris-api-examples
export COGNERIS_RELEASE="$COGNERIS_CHECKOUT/release"
export COGNERIS_CONSUMER=/absolute/path/to/my-cogneris-consumer
```

Build TypeScript SDK and CLI tarballs plus the Python wheel in the checkout:

```bash
cd "$COGNERIS_CHECKOUT"
npm ci
npm run build --prefix sdks/typescript
npm run build:cli
mkdir -p "$COGNERIS_RELEASE"
npm pack ./sdks/typescript --pack-destination "$COGNERIS_RELEASE"
npm pack ./cli --pack-destination "$COGNERIS_RELEASE"
(cd sdks/python && uv build --wheel --out-dir "$COGNERIS_RELEASE")
```

Set up the separate consumer project. This block installs both npm tarballs in
one operation so the CLI's exact `1.0.0` SDK dependency is satisfied locally,
installs the wheel into a consumer-local virtual environment, and copies the
runnable examples to paths that exist in the consumer:

<!-- consumer-setup:start -->
```bash
export COGNERIS_CHECKOUT="${COGNERIS_CHECKOUT:-/absolute/path/to/cogneris-api-examples}"
export COGNERIS_RELEASE="${COGNERIS_RELEASE:-$COGNERIS_CHECKOUT/release}"
export COGNERIS_CONSUMER="${COGNERIS_CONSUMER:-/absolute/path/to/my-cogneris-consumer}"
mkdir -p "$COGNERIS_CONSUMER/examples/typescript" "$COGNERIS_CONSUMER/examples/python"
cp "$COGNERIS_CHECKOUT/examples/typescript/quickstart.mjs" "$COGNERIS_CONSUMER/examples/typescript/"
cp "$COGNERIS_CHECKOUT/examples/python/quickstart.py" "$COGNERIS_CONSUMER/examples/python/"
cd "$COGNERIS_CONSUMER"
test -f package.json || npm init --yes
npm install "$COGNERIS_RELEASE/cogneris-ai-document-ai-sdk-1.0.0.tgz" "$COGNERIS_RELEASE/cogneris-ai-document-ai-cli-1.0.0.tgz"
uv venv --python "${PYTHON_BIN:-python3}" .venv
uv pip install --python .venv/bin/python "$COGNERIS_RELEASE/cogneris_document_ai_sdk-1.0.0-py3-none-any.whl"
```
<!-- consumer-setup:end -->

## TypeScript: upload, submit, poll, and download

The runnable example imports `CognerisClient` from the official installed
`@cogneris-ai/document-ai-sdk` package. Synchronous extraction sends the file as
`multipart/form-data` with its MIME type (`application/pdf`, `image/png`, ...) and
prints the envelope status, the applied `templateId` and every extracted field
with its value and confidence (shows fields and values: partners' decision,
WOR-207). Add `--hide-values` to print only the field names:

```bash
cd "$COGNERIS_CONSUMER"
node ./examples/typescript/quickstart.mjs extract /path/to/document.pdf
```

For the complete asynchronous public path, upload a document, submit it, poll
to a terminal state, and download the result. The example keeps artifact
references and result bytes out of stdout and prints only the job summary.

```bash
cd "$COGNERIS_CONSUMER"
node ./examples/typescript/quickstart.mjs async-file Extraction /path/to/document.pdf
```

The maintained interface used by the example is:

```js
const client = new CognerisClient({ apiKey: process.env.COGNERIS_API_KEY, region: "eu" });
const envelope = await client.extract(file, { fileName: "document.pdf" });
const artifact = await client.uploadArtifact(file, { fileName: "document.pdf" });
const submission = await client.submitJob("Extraction", artifact.reference);
const job = await client.waitForJob(submission.jobId);
await client.downloadArtifact(job.outputReference);
```

## Python: upload, submit, poll, and download

The Python example imports `CognerisClient` from the installed
`cogneris-document-ai-sdk` wheel:

```bash
cd "$COGNERIS_CONSUMER"
./.venv/bin/python ./examples/python/quickstart.py extract /path/to/document.pdf
./.venv/bin/python ./examples/python/quickstart.py async-file Extraction /path/to/document.pdf
```

The equivalent maintained interface is:

```python
client = CognerisClient(api_key=os.environ["COGNERIS_API_KEY"], region="eu")
envelope = client.extract(contents, file_name="document.pdf")
artifact = client.upload_artifact(contents, file_name="document.pdf")
submission = client.submit_job("Extraction", artifact.reference)
job = client.wait_for_job(submission.job_id)
client.download_artifact(job.output_reference)
client.close()
```

## .NET 8: local NuGet package

`Cogneris.DocumentAI.1.0.0.nupkg` is an owner-provided local artifact targeting
`net8.0`. For the verified public release, see the NuGet.org link above. To
use a local artifact instead, create a separate .NET 8
consumer, copy the runnable example, add the package with the explicit local
source, and restore public transitive dependencies from NuGet.org:

```bash
mkdir -p "$COGNERIS_CONSUMER/dotnet"
cd "$COGNERIS_CONSUMER/dotnet"
dotnet new console --framework net8.0
cp "$COGNERIS_CHECKOUT/examples/dotnet/Quickstart.cs" Program.cs
dotnet add package Cogneris.DocumentAI --version 1.0.0 --source "$COGNERIS_RELEASE" --no-restore
dotnet restore --source "$COGNERIS_RELEASE" --source https://api.nuget.org/v3/index.json
dotnet run -- extract /path/to/document.pdf
```

The example maps `COGNERIS_REGION=eu|us` to `CognerisRegion.Eu` or
`CognerisRegion.Us`. It demonstrates `ExtractAsync`, `SubmitJobAsync`,
`GetJobAsync`, `WaitForJobAsync`, and `CancelJobAsync`; choose the command shown
by `dotnet run` usage. The facade sends bearer authentication and multipart
uploads, honors `Retry-After`, and supports `CancellationToken`. It reports
sanitized `CognerisApiException`, `CognerisTransportException`,
`CognerisResponseException`, `CognerisJobTerminalException`, and
`CognerisMaxAttemptsException` rather than retaining response bodies or keys.

## Java 17: local Maven artifact

Stage the exact `cogneris-document-ai-sdk-1.0.0.jar` and
`cogneris-document-ai-sdk-1.0.0.pom` as one local Maven artifact. A full JDK 17
with `javac` and Apache Maven 3.9 or newer are required; `jdk4py` is not a full
compiler JDK on this host.

```bash
export COGNERIS_MAVEN_REPOSITORY="$COGNERIS_CONSUMER/java/maven-repository"
export COGNERIS_MAVEN_COORDINATES="$COGNERIS_MAVEN_REPOSITORY/ai/cogneris/cogneris-document-ai-sdk/1.0.0"
mkdir -p "$COGNERIS_MAVEN_COORDINATES"
cp "$COGNERIS_RELEASE/cogneris-document-ai-sdk-1.0.0.jar" "$COGNERIS_MAVEN_COORDINATES/"
cp "$COGNERIS_RELEASE/cogneris-document-ai-sdk-1.0.0.pom" "$COGNERIS_MAVEN_COORDINATES/"
```

Create `$COGNERIS_CONSUMER/java/pom.xml` with the dependency bound to that
explicit local repository. In this local-artifact example, Maven Central supplies
public transitive dependencies and build plugins, while the Cogneris package
resolves from `COGNERIS_MAVEN_REPOSITORY`:

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>example</groupId>
  <artifactId>cogneris-quickstart</artifactId>
  <version>1.0.0</version>
  <properties>
    <maven.compiler.release>17</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <repositories>
    <repository>
      <id>cogneris-local-release</id>
      <url>file://${env.COGNERIS_MAVEN_REPOSITORY}</url>
    </repository>
  </repositories>
  <dependencies>
    <dependency>
      <groupId>ai.cogneris</groupId>
      <artifactId>cogneris-document-ai-sdk</artifactId>
      <version>1.0.0</version>
    </dependency>
  </dependencies>
</project>
```

Copy the example into Maven's source layout, compile it, resolve the runtime
classpath from the POM, and invoke it with only the compiled example plus the
resolved package dependencies:

```bash
export COGNERIS_JAVA_CONSUMER="$COGNERIS_CONSUMER/java"
mkdir -p "$COGNERIS_JAVA_CONSUMER/src/main/java"
cp "$COGNERIS_CHECKOUT/examples/java/Quickstart.java" \
  "$COGNERIS_JAVA_CONSUMER/src/main/java/Quickstart.java"
cd "$COGNERIS_JAVA_CONSUMER"
mvn --batch-mode compile dependency:build-classpath \
  -Dmdep.outputFile=target/runtime-classpath.txt
export COGNERIS_JAVA_CLASSPATH="$(tr -d '\r\n' < target/runtime-classpath.txt)"
java -cp "target/classes:$COGNERIS_JAVA_CLASSPATH" Quickstart extract /path/to/document.pdf
```

The command is a package-only first-result path: the consumer has no reference
to `sdks/java` and Maven resolves the Cogneris coordinate from the explicit
local repository. To use the verified public release instead, use the Maven
Central dependency shown under Package availability. The
example maps `COGNERIS_REGION=eu|us` to `CognerisClient.Region.EU` or
`CognerisClient.Region.US` and demonstrates `extract`, `submitJob`, `getJob`,
`waitForJob`, and `cancelJob`. The facade sends bearer authentication and
multipart uploads, honors `Retry-After`, bounds waits by attempts and a total
timeout, preserves caller interruption for `waitForJob`, and exposes only safe
typed `CognerisException` subclasses for API, transport, response, terminal,
and maximum-attempt failures.

All four SDKs support asynchronous operations `Extraction`, `Classification`,
`ZeroShot`, `Crop`, `Split`, and `Facematch`. Polling honors integer `Retry-After` hints,
stops on success/failure/cancellation, and uses a bounded attempt count.

## CLI

The consumer-local binary is `./node_modules/.bin/cogneris`. Invoke that path
from `$COGNERIS_CONSUMER`; a local npm install does not add it to the user's
shell `PATH`. Its supported grammar is exactly:

```text
./node_modules/.bin/cogneris [--region us|eu] extract <file>
./node_modules/.bin/cogneris [--region us|eu] jobs submit --operation <operation> --input-reference <reference>
./node_modules/.bin/cogneris [--region us|eu] jobs get <job-id>
./node_modules/.bin/cogneris [--region us|eu] jobs wait <job-id>
./node_modules/.bin/cogneris [--region us|eu] jobs cancel <job-id>
```

`--region` overrides `COGNERIS_REGION`. The CLI has no `--api-key` or public
base-URL option. Success is JSON on stdout. Configuration/usage failures exit
2; controlled API/runtime failures exit 1 and go to stderr. CLI JSON can include
contract response fields, so treat it as sensitive unless you reduce it to a
safe status summary before sharing it.

### First result with a sandbox key

Install the published CLI as shown under [Package availability](#package-availability).
From that consumer directory, export a temporary sandbox key as `COGNERIS_API_KEY`,
export `COGNERIS_REGION` with the tenant's region, and use a synthetic `document.pdf`.
The shell example needs `curl` and `jq`. The public artifact routes handle file
transfer, and the CLI handles job submission and polling.

```bash
(
  set -euo pipefail
  case "${COGNERIS_REGION:-eu}" in
    eu) api=https://api-eu.cogneris.ai ;;
    us) api=https://api-us.cogneris.ai ;;
    *) printf 'Set COGNERIS_REGION to eu or us.\n' >&2; exit 2 ;;
  esac
  case "${COGNERIS_API_KEY:-}" in
    xtkt_test_?*) ;;
    *) printf 'Set COGNERIS_API_KEY to an active sandbox key.\n' >&2; exit 2 ;;
  esac

  api_call() {
    printf 'Authorization: Bearer %s\n' "$COGNERIS_API_KEY" |
      curl --silent --show-error --fail --max-time 120 --header @- "$@"
  }

  cli=./node_modules/.bin/cogneris
  input_reference=$(api_call --form 'file=@document.pdf;type=application/pdf' \
    "$api/api/v1/artifacts" | jq -er '.data.reference')
  job_id=$("$cli" jobs submit --operation Extraction --input-reference "$input_reference" |
    jq -er '.jobId')
  output_reference=$("$cli" jobs wait "$job_id" | jq -er '.outputReference')
  (umask 077; set -o noclobber; api_call --get --data-urlencode "reference=$output_reference" \
    "$api/api/v1/artifacts/content" > result.json)
  printf 'Downloaded result.json for job %s\n' "$job_id"
)
```

The CLI uses bounded polling and exits with an error if the job fails or the
wait limit is reached. A successful download is saved to `result.json`. The
example refuses to overwrite an existing file.

Use `Extraction` without a template ID with this sandbox key. A synchronous
CLI `extract` call with the same key receives HTTP `403` with the API code
`environment.sandbox_route_unavailable`. Use the asynchronous flow above, or
use a production key if you intend to run synchronous extraction. Sandbox jobs
do not consume credits or production quota.

Revoke the temporary key in **Vision → Developers → API Keys** after the test.
With the revoked key still in `COGNERIS_API_KEY`, run
`./node_modules/.bin/cogneris jobs get <job-id>` with the ID printed above.
Verify that it fails with HTTP `401`, then unset `COGNERIS_API_KEY`.

## Responses and errors

Successful synchronous document calls return an `Envelope`: `data` is the
operation payload, `meta` is the `ServiceResponseMeta` shared with the job
endpoints (`httpStatusCode`, `messages`, structured `errors`, and the
`creditsConsumed` charge for the call), and `hasErrors` is the fast
failure indicator. Extracted fields live in `data.metadata`, keyed by your
template's field names, each with its `value` and `confidence` (and `page`/`bbox`
when located). The quickstart examples show fields and values (partners'
decision, WOR-207); values are document content, so use `--hide-values` to print
only the field names before sharing the output. They never print raw bodies. Always send each upload with its MIME type: a multipart
part without one is refused with `415 ADMISSION_UNSUPPORTED_MEDIA_TYPE` when the
API cannot infer the type.

Asynchronous job endpoints use the same wire envelope. The maintained SDK
helpers unwrap its `data` payload, so `submitJob`/`submit_job`, `getJob`/`get_job`,
and polling return the typed job payload directly. Cancellation is accepted with
HTTP 202 and returns `{jobId, cancellationRequested}` after unwrapping.

Artifact upload uses the generated `ArtifactsApi` operation in all four
languages, but only TypeScript and Python add a `CognerisClient` convenience
method. Their maintained methods unwrap the service envelope and return the
typed `Artifact`; the C# and Java generated operations expose generated
response models:

| Language | Maintained upload entry point | Input and result |
|---|---|---|
| TypeScript | `CognerisClient.uploadArtifact(file)` | `Blob` or `File`; returns unwrapped `Artifact` |
| Python | `CognerisClient.upload_artifact(content, file_name=...)` | bytes or binary stream plus required filename; returns unwrapped `Artifact` |
| C# | `ArtifactsApi.UploadArtifactAsync(FileParameter)` | generated operation; returns `IUploadArtifactApiResponse` |
| Java | `ArtifactsApi.uploadArtifact(File)` | generated operation; returns `ArtifactUploadEnvelope` |

Downloads follow the same split: TypeScript and Python have
`CognerisClient.downloadArtifact` / `download_artifact`; C# and Java expose
`ArtifactsApi.DownloadArtifactAsync` / `ArtifactsApi.downloadArtifact`.
Pass the returned artifact reference unchanged to job submission.

The maintained SDK helpers raise typed, locally controlled errors. TypeScript
uses `CognerisApiError`, `CognerisJobTerminalError`, and
`CognerisMaxAttemptsError`; Python additionally distinguishes
`CognerisTransportError` and `CognerisResponseError`. C# and Java expose the
corresponding safe `CognerisApiException`, `CognerisTransportException`,
`CognerisResponseException`, `CognerisJobTerminalException`, and
`CognerisMaxAttemptsException` types. Branch on the error type, HTTP `status`,
terminal job `status`, or `retryable` when present. Do not log the whole request,
response, exception context, document, or credential.

## Public contract limits

- Uploads use `multipart/form-data`. Accepted extensions are `.pdf`, `.png`,
  `.jpg`, `.jpeg`, `.tiff`, `.tif`, `.bmp`, `.doc`, and `.docx`.
- The maximum is 10 MB per file except `/Document/split`, which accepts 32 MB.
- There is no fetch-by-URL upload: synchronous documents travel in the request
  body. Asynchronous submission takes the `artifact://` reference that
  `POST /api/v1/artifacts` returns. The generated SDKs expose the Artifacts API
  in all four languages, and TypeScript and Python also provide
  `CognerisClient` helpers.
- One fixed-window limit covers the contract: 50 requests per API key per
  1-minute window. Excess requests return HTTP 429.
- Schema is selected by tenant configuration and the document itself. There is
  no public schema or template parameter on extraction requests.
- Per-field evidence travels inside the extraction response: each entry of
  `data.metadata` is an `ExtractedField` carrying `value`, `confidence`, and,
  when the value was located on the page, `page`, `bbox`, and `bbox_confidence`.
  Separate evidence, cost, destination, and webhook-signature APIs are absent
  from OpenAPI contract `2026-10-30`. Do not fabricate calls or infer private
  service behavior for those capabilities.
- Fraud verification (`POST /api/v1/fraud-verify` and
  `GET /api/v1/fraud-verify/{requestId}`) is a generated API operation in every
  SDK (`verifyDocumentFraud`/`verify_document_fraud`). It needs a production key
  with `fraud-verify.write` (`fraud-verify.read` to read back) and a tenant whose
  administrator enabled fraud detection; it costs 8 credits per analysis.
- `CognerisClient` is the maintained document/job helper. Portal,
  administrative, and internal APIs are not SDK helper features. Public Portal
  operations that exist in the generated contract have separate scopes and
  response rules; this quickstart does not present them as document helpers.

## Postman path

The existing Postman workflow remains supported:

1. Import [`postman/Cogneris-API.postman_collection.json`](postman/Cogneris-API.postman_collection.json).
2. Set the secret collection variable `bearerToken` to a valid key. The
   committed value is intentionally empty.
3. Use **Documents → extraction → Extract structured fields from a document**
   and select a local file in the `file` form-data field.
4. Keep optional form-data fields deselected unless needed.

`ComplementaryPrompt` is appended verbatim to the model prompt. Classifier and
facematch accept multiple files. The collection defaults to the EU endpoint;
set `baseUrl` to `https://api-us.cogneris.ai` for a US-hosted tenant.

The opt-in live smoke reads the same `COGNERIS_API_KEY` (a live key) and a
non-sensitive local file. It reports response shape, not extracted values:

```bash
COGNERIS_API_KEY=xtkt_live_... npm run smoke:live -- --file /path/to/document.pdf
```

It calls the EU endpoint by default. For a US-hosted tenant, add
`--base-url https://api-us.cogneris.ai` to this live-smoke command.

The SDK examples and CLI read only `COGNERIS_API_KEY` and `COGNERIS_REGION`.

## Integrate from your editor with the MCP server

The Cogneris MCP server puts the platform inside the AI assistant of your code
editor (VS Code with Copilot, Visual Studio, Cursor, Claude Code, or any Model
Context Protocol client). Once connected, the assistant searches the Cogneris
documentation, reads the exact contract of any route, and writes integration
code that reads the key from `COGNERIS_API_KEY`, like the examples here. It can
also create sandbox API keys and webhook endpoints, and train classifiers on
your tenant, with the same metering and audit trail as the REST API.

Full guide: [Connect your editor to the MCP server](https://docs.cogneris.ai/docs/developers/mcp-server)
· [Prompt cookbook](https://docs.cogneris.ai/docs/developers/mcp-prompts)
· [Video tutorials](https://docs.cogneris.ai/docs/developers/videos).

**1. Pick your region's server.** Use the region of the API host you call:

| Region | MCP server URL |
| --- | --- |
| Europe (default) | `https://mcp-eu.cogneris.ai/` |
| United States | `https://mcp-us.cogneris.ai/` |

The endpoint is the root path `/`. A URL with a `/mcp` sub-path answers `404`.

**2. Generate a developer token.** In the Cogneris platform open
**Vision → MCP**, name the token after where it is used, choose 30 or 90 days,
and choose the scopes: `mcp.read` and `mcp.write` are ticked by default; add
`apikeys.manage` and `webhooks.manage` only if the assistant should manage API
keys and webhooks. The token is shown once. It connects your editor; it is
**not** an API key, and your application code keeps calling the REST API with
`COGNERIS_API_KEY`.

**3. Add the server to your editor.** VS Code reads `.vscode/mcp.json`. The
token is a password input kept in VS Code's secret storage, so this file is
safe to commit:

```json
{
  "inputs": [
    {
      "id": "cogneris-token",
      "type": "promptString",
      "password": true,
      "description": "Cogneris developer token"
    }
  ],
  "servers": {
    "cogneris": {
      "type": "http",
      "url": "https://mcp-eu.cogneris.ai/",
      "headers": { "Authorization": "Bearer ${input:cogneris-token}" }
    }
  }
}
```

Claude Code registers it with one command:

```bash
claude mcp add --transport http Cogneris https://mcp-eu.cogneris.ai/ \
  --header "Authorization: Bearer <YOUR_COGNERIS_TOKEN>"
```

Cursor (`~/.cursor/mcp.json`) and Visual Studio (`%USERPROFILE%\.mcp.json`)
hold the token in plain text: keep those files in your user profile and out of
any repository. Their snippets are in the
[full guide](https://docs.cogneris.ai/docs/developers/mcp-server#add-the-server-to-your-editor).
In VS Code and Visual Studio, use Copilot Chat in **Agent** mode with the
Cogneris tools enabled.

**4. Check the connection.** Ask the assistant *"Who am I connected as on
Cogneris?"*. It calls `cogneris_whoami` and answers with your tenant, sandbox or
production, the granted scopes, and the API base URL your code should call.

Without a token, an MCP client can sign in through the browser (authorization
code with PKCE). That session lasts one hour and grants only `mcp.read` and
`mcp.write`; use a developer token to stay connected for days or to manage API
keys and webhooks.

Before you let an agent drive:

- API keys created from the editor are sandbox (`xtkt_test_`) by default; a
  production key needs your explicit confirmation.
- A new API key or webhook signing secret appears in a single answer. Have the
  assistant write it to your git-ignored `.env`, never into source.
- Document processing and Build AI spend credits; an agent looping over a folder
  spends real budget, so cap it in the prompt and in the tenant cost cap.
- Create calls are not idempotent: a retried create makes a duplicate.

The MCP server also reaches capabilities the API serves but the published
contract in this repository does not yet describe: custom classifiers,
workflows and workflow runs, and Build AI. They have no generated SDK
operations here. Ask the assistant for them, or check
[docs.cogneris.ai](https://docs.cogneris.ai/) before calling them directly.

## Regeneration, support, and versions

Regenerate Postman and verify deterministic SDK output with:

```bash
npm run generate
npm run generate:sdks
npm test
npm run check:sdks
```

The OpenAPI source is copied from `cogneris-site/src/openapi.yaml`. The Postman
generator removes unstable converter IDs, adds an empty secret-typed
`bearerToken`, and uses a fixed random seed so identical input produces the
same committed collection. Neither generator persists credentials.

See [`SUPPORT.md`](SUPPORT.md) for support and security reporting boundaries and
[`VERSIONING.md`](VERSIONING.md) for Semantic Versioning, dated OpenAPI
compatibility, and deprecation notice policy.

See [`RELEASING.md`](RELEASING.md) for local artifact verification, the manual
dry-run workflow, and the owner-controlled gates required before publication.
