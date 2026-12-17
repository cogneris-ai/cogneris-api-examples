# SDK release workflow

The package identities are `@cogneris-ai/document-ai-sdk`,
`@cogneris-ai/document-ai-cli`, `cogneris-document-ai-sdk`,
`Cogneris.DocumentAI`, and `ai.cogneris:cogneris-document-ai-sdk`.
The npm [SDK 0.1.0](https://www.npmjs.com/package/@cogneris-ai/document-ai-sdk/v/0.1.0)
and [CLI 0.1.0](https://www.npmjs.com/package/@cogneris-ai/document-ai-cli/v/0.1.0)
were bootstrapped through owner-controlled publication on 2026-09-21. Both public
tarballs matched the approved artifacts, and their public installations passed
five SDK and twelve CLI consumer tests. This bootstrap did not create GitHub
Actions provenance; future automated releases require the trusted publishers below.
[cogneris-document-ai-sdk 0.1.0](https://pypi.org/project/cogneris-document-ai-sdk/0.1.0/)
was published to PyPI through trusted publishing on 2026-09-21; its public wheel
matched the CI artifact and passed all seven installed SDK checks.
Version `1.0.1` of both npm packages and the Python SDK was published by
[release run 41255908905](https://github.com/cogneris-ai/cogneris-api-examples/actions/runs/41255908905)
from commit `9dc8b41ccc59045d3c3d6f2f8da98386f510e93f`; both publication jobs
succeeded. Public registry readback on 2026-11-17 confirmed all three versions.
[Cogneris.DocumentAI 0.1.0](https://www.nuget.org/packages/Cogneris.DocumentAI/0.1.0)
was published to NuGet.org and verified by public installation on 2026-09-21.
[ai.cogneris:cogneris-document-ai-sdk:0.1.0](https://repo.maven.apache.org/maven2/ai/cogneris/cogneris-document-ai-sdk/0.1.0/)
was published through the Central Portal on 2026-09-21. The public binary, POM,
sources, and Javadoc matched the approved artifacts; all four PGP signatures
were verified, and nineteen Java 17 consumer tests passed after a clean public
installation. No repository workflow publishes to NuGet; Maven Central publication
is automated through the `publish-maven` job in `.github/workflows/release-sdks.yml`
using the Sonatype Central Portal Publisher API.
Maven Central versions are immutable: do not upload `0.1.0` again. Future Java
releases require a new version, signed artifacts, and a separately verified
Central Portal publication.
Public distribution of version `0.1.0` under Apache License 2.0 was authorized
by COGNERIS,INC. on 2026-09-17. The release artifacts must carry the repository
`LICENSE` and `NOTICE` files and matching SPDX metadata.

For local generation, builds, and verification, install Node.js 24, npm 10+,
Python 3.12, .NET 8, a full JDK 17 with `javac`, and `uv`/`uvx` on `PATH`, then
run `npm ci`. The TypeScript
generator requires Node.js >=22.18.0; the installed SDK and CLI require only
Node.js >=20.0.0 for their built-in `File`/`fetch` runtime and npm 9+ for local
installation. The Python wheel requires Python `>=3.9,<4.0`; uv is used for
building and isolated verification here, and is not needed for ordinary Python
runtime use or installation of an existing wheel with pip. `uv build` resolves
the wheel build backend declared in `pyproject.toml`.
The pinned `jdk4py==17.0.9.2` runtime runs generation and is a runtime fallback,
but it is not a full compiler JDK on this host. Java package builds and consumer
compilation therefore require a full JDK 17 with `javac`.

Python generation uses `openapi-python-client==0.26.2` with an explicit
`uvx --with ruff==0.13.3` dependency pin from `scripts/sdk-config/generators.json`.
This is the formatter version resolved by the existing generator environment;
the manifest records both pins. Do not upgrade the formatter independently
without regenerating and checking the committed SDK output.

`.github/workflows/release-sdks.yml` accepts only a manual `workflow_dispatch`.
Supply the exact SemVer already committed in all five package families (currently
`1.0.1`, without a `v` prefix). The default `dry_run: true` executes public
validation scripts, builds the eight package files below, installs those exact
artifacts in fresh package-only consumers, and uploads them with a SHA-256
manifest for 14 days:

- `cogneris-ai-document-ai-sdk-1.0.1.tgz`
- `cogneris-ai-document-ai-cli-1.0.1.tgz`
- `cogneris_document_ai_sdk-1.0.1-py3-none-any.whl`
- `Cogneris.DocumentAI.1.0.1.nupkg`
- `cogneris-document-ai-sdk-1.0.1.jar`
- `cogneris-document-ai-sdk-1.0.1-sources.jar`
- `cogneris-document-ai-sdk-1.0.1-javadoc.jar`
- `cogneris-document-ai-sdk-1.0.1.pom`

The Java binary JAR, sources JAR, Javadoc JAR, and POM metadata sidecar are one
package family, so the dry run produces exactly five package families and eight
package files.
It requires no publishing credentials or OIDC permission. Dry runs upload unsigned
integrity metadata; they do not claim a signed provenance attestation.

One build supplies the Python 3.9–3.14 compatibility matrix. Every matrix job
verifies and installs the same wheel and runs installed SDK/example loopback tests;
it does not regenerate SDKs or rebuild packages. The full Node 24/Python 3.12 job
retains the Postman tests and runs a high-severity dependency audit, SDK drift,
SDK verification, CLI build/tests, documentation/examples, and the aggregate suite.
These are the currently tested Python minors within the package's declared
`>=3.9,<4.0` range.

Build outputs include an immutable Actions artifact ID and the manifest digest.
Consumers require that exact ID, independently compare the manifest digest, verify
all package digests, source commit, names, versions, and the CLI's exact SDK
dependency. Publication jobs do not rebuild or install package code: npm and PyPI
publish the verified tarballs or wheel, and Maven Central signs and uploads the
verified Java JAR, sources JAR, Javadoc JAR, and POM bundle. There is no NuGet
publication job.

## External gates before a real release

An owner must complete these steps outside this workflow:

1. Confirm package-name ownership and that the committed Apache-2.0 license,
   NOTICE, and public-release authorization remain applicable to the exact
   source commit being released.
   Keep the owner-approved GitHub Security Advisories channel documented in
   `SUPPORT.md` enabled. Configure `sdk-release` as a protected GitHub environment
   with an owner review gate and deployment restricted to `main`. YAML referencing
   an environment cannot itself create its reviewer protection. Only then set the
   environment configuration variable `SDK_RELEASE_READY` to the string `true`.
2. For npm, confirm ownership/bootstrap of **both** `@cogneris-ai` package names.
   Their committed metadata must use
   `git+https://github.com/cogneris-ai/cogneris-api-examples.git`. Register a
   trusted publisher for each package, specifying this repository,
   `release-sdks.yml`, and `sdk-release`; authorize direct `npm publish` explicitly.
   Initial npm registration/bootstrap needs an owner-controlled process outside
   this workflow; there is no token-based bootstrap fallback here. Confirm the
   repository is public for npm provenance, then set the environment configuration variable
   `SDK_NPM_TRUSTED_PUBLISHING_READY` to `true`.
3. For PyPI, register a pending or existing trusted publisher for
   `cogneris-document-ai-sdk`, this repository, `release-sdks.yml`, and environment
   `sdk-release`. Set `SDK_PYPI_TRUSTED_PUBLISHING_READY` to `true` only after the
   registry configuration is complete.
4. For Maven Central (Sonatype Central Portal), confirm ownership of the
   `ai.cogneris` namespace, generate a Central Portal user token, and publish the
   signing GPG public key to a public keyserver (`keyserver.ubuntu.com` or
   `keys.openpgp.org`). Store `MAVEN_CENTRAL_USERNAME`, `MAVEN_CENTRAL_TOKEN`,
   `MAVEN_GPG_PRIVATE_KEY` (ASCII-armored private key), and `MAVEN_GPG_PASSPHRASE`
   as secrets in the protected `sdk-release` GitHub environment, then set the
   environment variable `SDK_MAVEN_CENTRAL_PUBLISHING_READY` to `true`.

The `registry` input selects `all` (default), `npm`, `pypi`, or `maven`. Select only a
registry where the exact release version is not yet published and its prerequisites
are complete. Version `1.0.1` (OpenAPI contract `2026-10-30`) is already published
to npm and PyPI: do not dispatch a real release (`dry_run: false`) for `0.1.0`
or `1.0.1` to those registries. To publish `1.0.1` to Maven Central without
re-publishing npm or PyPI, dispatch `release-sdks.yml` on `main` with
`version: 1.0.1`, `registry: maven`, and `dry_run: false`. NuGet publication
remains separate and requires the owner gates above, including confirming
Apache-2.0 authorization for the exact source commit and verifying the artifacts
to be published. Dry-run validation remains supported. Use a single-registry
selection for an owner-reviewed partial-release recovery. Every selection
still builds and verifies all package families and runs the full Python matrix;
unselected publication jobs are skipped before requesting environment approval.

Real jobs require `dry_run: false`, the `main` ref, successful build and all Python
compatibility jobs, and the protected environment. npm and PyPI jobs alone receive
`id-token: write` and use no long-lived tokens or fallback credentials. The Maven
Central job receives only `contents: read` and scopes the Central Portal token and
GPG signing key secrets exclusively to `scripts/publish-maven-central.py` after
`scripts/sdk-release.py` verifies artifact integrity and readiness flags. npm
requires CLI >=11.5.1, a GitHub-hosted runner, and matching repository metadata;
PyPI authenticates through the pinned PyPA publishing action. The registry's OIDC
exchange (npm/PyPI) or Central Portal token and PGP signature verification
(Maven Central) is the final authority. Readiness variables are owner declarations,
not proof that a remote publisher is configured. npm's OIDC status cannot be tested
with `npm whoami`.

The workflow publishes npm packages with provenance, PyPI packages with PEP 740
attestations, and Maven Central bundles with detached GPG signatures (`.asc`) and
`.md5`/`.sha1` checksums. No GitHub attestation permission is requested because no
GitHub attestation API is used. The registry jobs are independent: a release can
partially succeed, and an already published version is not overwritten or silently
skipped. Resolve a partial release with an owner-reviewed recovery decision.

Local artifact checks (no registry publication):

```bash
release_root=$(mktemp -d)
npm run pack:sdks -- --version 1.0.1 --output "$release_root/artifacts"
manifest_sha=$(shasum -a 256 "$release_root/artifacts/manifest.json" | cut -d ' ' -f 1)
npm run verify:artifacts -- --version 1.0.1 --artifacts "$release_root/artifacts" \
  --manifest-sha256 "$manifest_sha" --source "$(git rev-parse HEAD)"
npm run test:workflows
```

The artifact builder refuses existing output directories and builds only in
owned temporary copies. Packaged source trees, the release builder, and root
dependency declarations must match the committed `HEAD`, including the index;
modified, deleted, staged, or untracked build inputs fail before packaging.
The builder uses a verified snapshot of Git object bytes, so a later source edit
cannot silently enter an artifact labeled with the earlier commit. Unrelated
files and excluded dependency/cache/build directories are preserved and excluded.

Verification inspects archive metadata without filesystem extraction. Only
regular files and canonical empty directory markers are accepted; links, special
files, unsafe or colliding paths, tar PAX extensions, and ZIP extra metadata are
rejected. The current package builders need no such extensions. Local and central
ZIP headers must agree, preventing alternate filename/link interpretations.
Inspection caps each archive at 16 MiB, 4,096 entries, 4 MiB per uncompressed
entry, and 32 MiB total uncompressed content. Package/manifest metadata is
limited to 64 KiB, names to 1 KiB, ZIP comments to 4 KiB, and the ZIP central
directory to 1 MiB. Only stored/deflate ZIP compression is accepted, avoiding
codecs with additional dictionary memory requirements. Size checks precede
archive hashing or bulk metadata reads;
tar extension headers are rejected before their payload is parsed. These
conservative limits cover the current npm and uv output without extraction.
Registry dependency downloads may be needed for clean installation; tests contact
only loopback API fixtures.

Every npm tarball, the Python wheel, the NuGet package, and the Java JAR carry
the Apache-2.0 `LICENSE` and `NOTICE` files plus their ecosystem's license
metadata. The POM is the Java package's metadata sidecar and records the
Apache-2.0 name and URL; the JAR is that family's legal-text container.

References: [npm trusted publishing](https://docs.npmjs.com/trusted-publishers/),
[npm provenance](https://docs.npmjs.com/generating-provenance-statements/),
[PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/using-a-publisher/),
[PyPI attestations](https://docs.pypi.org/attestations/).
