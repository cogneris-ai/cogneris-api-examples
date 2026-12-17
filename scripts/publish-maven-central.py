"""Sign verified Java SDK artifacts with GPG and publish them to Maven Central.

This script is invoked only after scripts/sdk-release.py has verified artifact
digests, source commit binding, and publication readiness gates. It uses the
Sonatype Central Portal Publisher API (no third-party Python packages).
"""
import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path


GROUP_PATH = "ai/cogneris"
ARTIFACT_ID = "cogneris-document-ai-sdk"
CENTRAL_API_BASE = "https://central.sonatype.com/api/v1/publisher"
SEMVER = re.compile(
    r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
    r"(?:-(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
    r"(?:\.(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*))*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def require_env(name, *, strip=True):
    raw = os.environ.get(name, "")
    require(bool(raw.strip()), f"required environment variable is missing or empty: {name}")
    return raw.strip() if strip else raw


def expected_java_files(version):
    require(SEMVER.fullmatch(version), "version must be explicit SemVer without a v prefix")
    return (
        f"{ARTIFACT_ID}-{version}.jar",
        f"{ARTIFACT_ID}-{version}.pom",
        f"{ARTIFACT_ID}-{version}-sources.jar",
        f"{ARTIFACT_ID}-{version}-javadoc.jar",
    )


def write_checksums(file):
    data = file.read_bytes()
    md5_path = file.with_name(file.name + ".md5")
    sha1_path = file.with_name(file.name + ".sha1")
    md5_path.write_text(hashlib.md5(data).hexdigest(), encoding="ascii")
    sha1_path.write_text(hashlib.sha1(data).hexdigest(), encoding="ascii")
    return md5_path, sha1_path


def sign_with_gpg(files, private_key, passphrase):
    with tempfile.TemporaryDirectory(prefix="cogneris-gpg-home-") as gnupg_home:
        os.chmod(gnupg_home, 0o700)
        env = dict(os.environ, GNUPGHOME=gnupg_home)
        env.pop("GPG_AGENT_INFO", None)
        try:
            imported = subprocess.run(
                ["gpg", "--batch", "--yes", "--import"],
                input=private_key.encode("utf-8"),
                env=env,
                capture_output=True,
            )
            require(imported.returncode == 0, "GPG private key import failed")

            signatures = []
            passphrase_bytes = passphrase.encode("utf-8")
            for file in files:
                signature = file.with_name(file.name + ".asc")
                signed = subprocess.run(
                    [
                        "gpg", "--batch", "--yes", "--pinentry-mode", "loopback",
                        "--passphrase-fd", "0", "--armor", "--detach-sign",
                        "--output", str(signature), str(file),
                    ],
                    input=passphrase_bytes,
                    env=env,
                    capture_output=True,
                )
                require(signed.returncode == 0 and signature.is_file(),
                        f"GPG signing failed for {file.name}")
                verified = subprocess.run(
                    ["gpg", "--batch", "--verify", str(signature), str(file)],
                    env=env,
                    capture_output=True,
                )
                require(verified.returncode == 0,
                        f"GPG signature verification failed for {file.name}")
                signatures.append(signature)
            return signatures
        finally:
            subprocess.run(
                ["gpgconf", "--kill", "gpg-agent"],
                env=env,
                capture_output=True,
            )


def build_bundle_zip(version, artifacts_dir, output_zip, *, private_key, passphrase,
                     signer=sign_with_gpg):
    source_dir = Path(artifacts_dir).resolve()
    require(source_dir.is_dir() and not source_dir.is_symlink(),
            "artifacts directory must be a real directory")
    filenames = expected_java_files(version)
    with tempfile.TemporaryDirectory(prefix="cogneris-maven-bundle-") as staging_name:
        staging = Path(staging_name)
        coordinate_dir = staging / GROUP_PATH / ARTIFACT_ID / version
        coordinate_dir.mkdir(parents=True)
        staged_files = []
        for name in filenames:
            origin = source_dir / name
            require(origin.is_file() and not origin.is_symlink(),
                    f"missing verified Java release artifact: {name}")
            target = coordinate_dir / name
            shutil.copyfile(origin, target)
            staged_files.append(target)

        signer(staged_files, private_key, passphrase)
        for staged_file in staged_files:
            write_checksums(staged_file)

        bundle_entries = []
        for staged_file in staged_files:
            for suffix in ("", ".asc", ".md5", ".sha1"):
                entry = staged_file.with_name(staged_file.name + suffix)
                require(entry.is_file(), f"missing bundle member: {entry.name}")
                bundle_entries.append(entry)

        output_path = Path(output_zip)
        with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for entry in sorted(bundle_entries):
                arcname = entry.relative_to(staging).as_posix()
                archive.write(entry, arcname=arcname)
    return output_path


def auth_header(username, token):
    encoded = base64.b64encode(f"{username}:{token}".encode("utf-8")).decode("ascii")
    return f"Bearer {encoded}"


def build_multipart_body(field_name, filename, content_bytes, content_type="application/zip"):
    boundary = f"----CognerisMavenBundle{uuid.uuid4().hex}"
    parts = [
        f"--{boundary}\r\n".encode("ascii"),
        (
            f'Content-Disposition: form-data; name="{field_name}"; '
            f'filename="{filename}"\r\n'
        ).encode("utf-8"),
        f"Content-Type: {content_type}\r\n\r\n".encode("ascii"),
        content_bytes,
        f"\r\n--{boundary}--\r\n".encode("ascii"),
    ]
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def upload_bundle(bundle_zip, *, username, token, deployment_name,
                  publishing_type="AUTOMATIC", api_base=CENTRAL_API_BASE):
    require(publishing_type in {"AUTOMATIC", "USER_MANAGED"},
            "publishing_type must be AUTOMATIC or USER_MANAGED")
    query = urllib.parse.urlencode({
        "name": deployment_name,
        "publishingType": publishing_type,
    })
    url = f"{api_base.rstrip('/')}/upload?{query}"
    bundle_bytes = Path(bundle_zip).read_bytes()
    body, content_type = build_multipart_body("bundle", Path(bundle_zip).name, bundle_bytes)
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": auth_header(username, token),
            "Content-Type": content_type,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            deployment_id = response.read().decode("utf-8").strip()
            require(bool(deployment_id), "Central Portal returned an empty deployment ID")
            return deployment_id
    except urllib.error.HTTPError as error:
        raise ValueError(
            f"Central Portal upload failed with HTTP {error.code}"
        ) from None


def poll_deployment(deployment_id, *, username, token, publishing_type="AUTOMATIC",
                    api_base=CENTRAL_API_BASE, timeout_seconds=900, interval_seconds=15,
                    sleep_fn=time.sleep):
    target_states = {"PUBLISHED"} if publishing_type == "AUTOMATIC" else {"VALIDATED", "PUBLISHED"}
    query = urllib.parse.urlencode({"id": deployment_id})
    url = f"{api_base.rstrip('/')}/status?{query}"
    deadline = time.monotonic() + timeout_seconds
    while True:
        request = urllib.request.Request(
            url,
            data=b"",
            method="POST",
            headers={
                "Authorization": auth_header(username, token),
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if 500 <= error.code < 600 and time.monotonic() < deadline:
                print(f"Central Portal status check returned transient HTTP {error.code}; retrying")
                sleep_fn(interval_seconds)
                continue
            raise ValueError(
                f"Central Portal status check failed with HTTP {error.code}"
            ) from None
        except urllib.error.URLError:
            if time.monotonic() < deadline:
                print("Central Portal status check hit a transient network error; retrying")
                sleep_fn(interval_seconds)
                continue
            raise ValueError("Central Portal status check timed out after network errors") from None

        state = payload.get("deploymentState", "")
        print(f"Central Portal deployment {deployment_id}: {state}")
        if state in target_states:
            return payload
        if state == "FAILED":
            errors = payload.get("errors")
            summary = json.dumps(errors, sort_keys=True) if errors else "no error details"
            raise ValueError(f"Central Portal deployment failed: {summary}")
        if time.monotonic() >= deadline:
            raise ValueError(
                f"Central Portal deployment timed out in state {state or 'UNKNOWN'}"
            )
        sleep_fn(interval_seconds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--artifacts", required=True)
    parser.add_argument("--publishing-type", default="AUTOMATIC",
                        choices=("AUTOMATIC", "USER_MANAGED"))
    parser.add_argument("--timeout-seconds", type=int, default=900)
    arguments = parser.parse_args()

    username = require_env("MAVEN_CENTRAL_USERNAME")
    token = require_env("MAVEN_CENTRAL_TOKEN")
    private_key = require_env("MAVEN_GPG_PRIVATE_KEY")
    passphrase = require_env("MAVEN_GPG_PASSPHRASE", strip=False)

    with tempfile.TemporaryDirectory(prefix="cogneris-maven-publish-") as workdir:
        bundle_zip = Path(workdir) / f"{ARTIFACT_ID}-{arguments.version}-bundle.zip"
        build_bundle_zip(
            arguments.version,
            arguments.artifacts,
            bundle_zip,
            private_key=private_key,
            passphrase=passphrase,
        )
        deployment_id = upload_bundle(
            bundle_zip,
            username=username,
            token=token,
            deployment_name=f"{ARTIFACT_ID}-{arguments.version}",
            publishing_type=arguments.publishing_type,
        )
        print(f"Uploaded Maven Central bundle; deployment ID: {deployment_id}")
        poll_deployment(
            deployment_id,
            username=username,
            token=token,
            publishing_type=arguments.publishing_type,
            timeout_seconds=arguments.timeout_seconds,
        )
        print(
            f"Published {GROUP_PATH.replace('/', '.')}:{ARTIFACT_ID}:{arguments.version} "
            "to Maven Central."
        )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, urllib.error.URLError) as error:
        print(f"Maven Central publication failed: {error}", file=sys.stderr)
        sys.exit(1)
