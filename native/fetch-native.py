#!/usr/bin/env python3
"""Download the prebuilt zvec C API library into runtimes/<rid>/native.

Upstream publishes an SDK archive per platform on every release, so nothing is
built from source here. Usage:

    python native/fetch-native.py            # this machine's platform
    python native/fetch-native.py linux-x64  # one or more RIDs
    python native/fetch-native.py all        # everything the NuGet package ships

Only zvec_c_api is taken from the archive: it has zvec itself linked in. The
archives also carry zvec.dll / libzvec.so, and on Windows a native zvec.dll next
to the managed Zvec.dll overwrites it (same name, case-insensitive file system).
"""

import hashlib
import io
import os
import platform
import sys
import tarfile
import urllib.request
import zipfile

TAG = "v0.9.0"
BASE = "https://github.com/alibaba/zvec/releases/download/" + TAG + "/"

# rid -> (release asset, sha256 of the asset, library file inside lib/)
# Bump TAG and refresh the hashes together (sha256sum of each downloaded asset).
# Upstream also ships android-arm64 and ios archives. They are left out: .NET for
# Android/iOS consume native code through workload-specific packaging (iOS wants a
# signed xcframework), and nothing here builds or tests a mobile app.
ASSETS = {
    "win-x64": (
        "zvec-sdk-windows-amd64.zip",
        "9133bca703ed61d2d3a1578faae12286584898c18eb4220c40d429ce399e8c19",
        "zvec_c_api.dll",
    ),
    "win-arm64": (
        "zvec-sdk-windows-arm64.zip",
        "17200580200b9b9b3aa755f09ca53f1488f15280ef1966a2becb3a1885aeba0c",
        "zvec_c_api.dll",
    ),
    "linux-x64": (
        "zvec-sdk-linux-amd64.tar.gz",
        "0cd86dc933617d0e7936f9119bbcba70bbe2462a840263ae97a8a65b651c1689",
        "libzvec_c_api.so",
    ),
    "linux-arm64": (
        "zvec-sdk-linux-arm64.tar.gz",
        "70c33edbf4226153506e937d578f1165a98b968ba6278a6aed4ab4523fd9c519",
        "libzvec_c_api.so",
    ),
    "linux-musl-x64": (
        "zvec-sdk-linux-musl-amd64.tar.gz",
        "fe29ff3d4c7d6ee1a71408decfc07661bcfde8eaccc22f9126e4387c06529fdd",
        "libzvec_c_api.so",
    ),
    "linux-musl-arm64": (
        "zvec-sdk-linux-musl-arm64.tar.gz",
        "8343032520068fded1117cb531716041adf1e40378e274a0db299b814b47f184",
        "libzvec_c_api.so",
    ),
    "osx-x64": (
        "zvec-sdk-osx-amd64.tar.gz",
        "7588311f544663babf14200bd95521e32474099d6d58ad88226c651d34a5d39f",
        "libzvec_c_api.dylib",
    ),
    "osx-arm64": (
        "zvec-sdk-osx-arm64.tar.gz",
        "c2ebce22a65a4abe11b8e4003d746bfa88e4ba5f3f94b8f5675dea3c5e4482f8",
        "libzvec_c_api.dylib",
    ),
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def current_rid():
    system = {"Windows": "win", "Linux": "linux", "Darwin": "osx"}[platform.system()]
    # Alpine and other musl distros report no glibc
    if system == "linux" and platform.libc_ver()[0] != "glibc":
        system = "linux-musl"
    machine = platform.machine().lower()
    arch = "arm64" if machine in ("arm64", "aarch64") else "x64"
    return system + "-" + arch


def extract(data, asset, lib):
    """Return the bytes of lib/<lib> from the archive."""
    if asset.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            for info in zf.infolist():
                # the Windows archive uses backslashes as path separators
                if info.filename.replace("\\", "/") == "lib/" + lib:
                    return zf.read(info)
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            for member in tf:
                if member.isfile() and member.name.lstrip("./") == "lib/" + lib:
                    return tf.extractfile(member).read()
    raise SystemExit("ERROR: lib/" + lib + " not found in " + asset)


def fetch(rid):
    asset, sha, lib = ASSETS[rid]
    print("Downloading " + asset + " (" + TAG + ")...")
    with urllib.request.urlopen(BASE + asset) as resp:
        data = resp.read()

    got = hashlib.sha256(data).hexdigest()
    if got != sha:
        raise SystemExit("ERROR: sha256 mismatch for " + asset + "\n  expected " + sha + "\n  got      " + got)

    out_dir = os.path.join(ROOT, "runtimes", rid, "native")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, lib)
    with open(out, "wb") as f:
        f.write(extract(data, asset, lib))
    print("  -> " + os.path.relpath(out, ROOT) + " (" + str(os.path.getsize(out) // (1024 * 1024)) + " MB)")


def main():
    rids = sys.argv[1:] or [current_rid()]
    if rids == ["all"]:
        rids = list(ASSETS)
    for rid in rids:
        if rid not in ASSETS:
            raise SystemExit("ERROR: unknown rid '" + rid + "'. Known: " + ", ".join(ASSETS))
    for rid in rids:
        fetch(rid)


if __name__ == "__main__":
    main()
