#!/usr/bin/env python3
"""Build and upload the Nuitka Commercial documentation channels."""

from __future__ import annotations

import argparse
import mimetypes
import os
import shutil
import subprocess
import sys
from pathlib import Path

WEBSITE_ROOT = Path(__file__).resolve().parent
CONFIG_DIR = WEBSITE_ROOT / "commercial_docs"
OUTPUT_ROOT = WEBSITE_ROOT / "output-commercial"
CHECKOUT_DIR = WEBSITE_ROOT / "Nuitka-commercial-internal"
DEFAULT_REPO = "git@github.com:Nuitka/Nuitka-commercial-internal.git"

# The staging branch is added to Nuitka-commercial-internal after the 4.5
# release.  Keep the map explicit so CI never silently builds a missing branch.
CHANNEL_BRANCHES = {"stable": "main"}


def _run(command: list[str], **kwargs) -> None:
    print("+", " ".join(str(part) for part in command))
    sys.stdout.flush()
    subprocess.run(command, check=True, **kwargs)


def _checkout(channel: str) -> Path:
    branch = CHANNEL_BRANCHES.get(channel)
    if branch is None:
        raise SystemExit(
            f"unknown docs channel {channel!r}; expected one of {sorted(CHANNEL_BRANCHES)}"
        )

    override = os.environ.get("NUITKA_COMMERCIAL_INTERNAL_PATH")
    if override:
        dest = Path(override).resolve()
        if not (dest / "commercial-docs").is_dir():
            raise SystemExit(
                f"NUITKA_COMMERCIAL_INTERNAL_PATH has no commercial-docs/ directory: {dest}"
            )
        return dest

    repo = os.environ.get("NUITKA_COMMERCIAL_REPO", DEFAULT_REPO)
    dest = CHECKOUT_DIR
    if not (dest / ".git").is_dir():
        if dest.exists():
            shutil.rmtree(dest)
        _run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                "--branch",
                branch,
                "--single-branch",
                repo,
                str(dest),
            ]
        )
    else:
        _run(["git", "-C", str(dest), "fetch", "--depth", "1", "origin", branch])
        _run(
            ["git", "-C", str(dest), "checkout", "--force", "-B", branch, "FETCH_HEAD"]
        )
        _run(["git", "-C", str(dest), "reset", "--hard", "FETCH_HEAD"])
        _run(["git", "-C", str(dest), "clean", "-fd"])
    return dest


def build(channel: str) -> None:
    source = _checkout(channel) / "commercial-docs"
    if not (source / "index.rst").is_file():
        raise SystemExit(f"commercial docs source has no index.rst: {source}")

    output = OUTPUT_ROOT / channel
    doctrees = OUTPUT_ROOT / ".doctrees" / channel
    for path in (output, doctrees):
        if path.exists():
            shutil.rmtree(path)
    output.parent.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["DOCS_CHANNEL"] = channel
    _run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-a",
            "-W",
            "--keep-going",
            "-c",
            str(CONFIG_DIR),
            "-d",
            str(doctrees),
            str(source),
            str(output),
        ],
        env=env,
    )
    if not (output / "index.html").is_file():
        raise SystemExit(
            f"commercial docs build did not produce {output / 'index.html'}"
        )
    print(f"built commercial docs channel {channel}: {output}")


def _normalize_targets(target: str) -> list[str]:
    if target == "both":
        return ["test", "prod"]
    if target in ("test", "prod"):
        return [target]
    raise ValueError(f"invalid docs upload target: {target!r}")


def _s3_client(target: str):
    prefix = f"DOCS_S3_{target.upper()}"
    required = {
        "DOCS_S3_ENDPOINT": os.environ.get("DOCS_S3_ENDPOINT"),
        "DOCS_S3_REGION": os.environ.get("DOCS_S3_REGION"),
        f"{prefix}_BUCKET": os.environ.get(f"{prefix}_BUCKET"),
        f"{prefix}_ACCESS_KEY_ID": os.environ.get(f"{prefix}_ACCESS_KEY_ID"),
        f"{prefix}_SECRET_ACCESS_KEY": os.environ.get(f"{prefix}_SECRET_ACCESS_KEY"),
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise SystemExit(
            "missing docs S3 environment variables: "
            + ", ".join(missing)
            + "\nsource ~/.config/nuitka/docs-s3.env before uploading"
        )

    import boto3
    from botocore.config import Config

    client = boto3.client(
        "s3",
        endpoint_url=required["DOCS_S3_ENDPOINT"],
        region_name=required["DOCS_S3_REGION"],
        aws_access_key_id=required[f"{prefix}_ACCESS_KEY_ID"],
        aws_secret_access_key=required[f"{prefix}_SECRET_ACCESS_KEY"],
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            retries={
                "mode": "standard",
                "total_max_attempts": 10,
            },
        ),
    )
    return client, required[f"{prefix}_BUCKET"]


def _list_keys(client, bucket: str, prefix: str) -> set[str]:
    keys: set[str] = set()
    paginator = client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        for item in page.get("Contents") or []:
            key = item["Key"]
            if not key.endswith("/"):
                keys.add(key)
    return keys


def _delete_keys(client, bucket: str, keys: list[str]) -> None:
    for offset in range(0, len(keys), 1000):
        batch = keys[offset : offset + 1000]
        client.delete_objects(
            Bucket=bucket,
            Delete={"Objects": [{"Key": key} for key in batch], "Quiet": True},
        )


def _upload_to_target(channel: str, target: str, local_files: dict[str, Path]) -> None:
    client, bucket = _s3_client(target)
    prefix = f"{channel}/"
    existing = _list_keys(client, bucket, prefix)

    # Upload index.html last so an observer never sees a new root page before its
    # assets are present.
    ordered = sorted(key for key in local_files if key != "index.html")
    if "index.html" in local_files:
        ordered.append("index.html")

    for relative in ordered:
        path = local_files[relative]
        content_type = mimetypes.guess_type(relative)[0] or "application/octet-stream"
        client.put_object(
            Bucket=bucket,
            Key=prefix + relative,
            Body=path.read_bytes(),
            ContentType=content_type,
        )

    wanted = {prefix + relative for relative in local_files}
    stale = sorted(existing - wanted)
    if stale:
        _delete_keys(client, bucket, stale)
    print(
        f"uploaded commercial docs channel {channel} to {target} bucket {bucket}: "
        f"{len(local_files)} files, removed {len(stale)} stale"
    )


def upload(channel: str, target: str) -> None:
    output = OUTPUT_ROOT / channel
    if not (output / "index.html").is_file():
        raise SystemExit(f"commercial docs channel {channel!r} is not built: {output}")

    local_files = {
        path.relative_to(output).as_posix(): path
        for path in output.rglob("*")
        if path.is_file()
    }
    if not local_files:
        raise SystemExit(f"commercial docs output is empty: {output}")

    for target_name in _normalize_targets(target):
        _upload_to_target(channel, target_name, local_files)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser(
        "build", help="check out and build one channel"
    )
    build_parser.add_argument(
        "--channel", choices=sorted(CHANNEL_BRANCHES), default="stable"
    )

    upload_parser = subparsers.add_parser("upload", help="upload a built channel to S3")
    upload_parser.add_argument(
        "--channel", choices=sorted(CHANNEL_BRANCHES), default="stable"
    )
    upload_parser.add_argument(
        "--target", choices=("test", "prod", "both"), default="both"
    )

    args = parser.parse_args()
    if args.command == "build":
        build(args.channel)
    else:
        upload(args.channel, args.target)


if __name__ == "__main__":
    main()
