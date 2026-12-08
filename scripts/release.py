"""Build and verify the files shipped with a GitHub release."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from zipfile import BadZipFile, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
CHECK_DIR = ROOT / "build" / "release-check"
MANIFEST = "SHA256SUMS"
NOTICES = {
    "LICENSE": "LICENSE",
    "THIRD_PARTY_NOTICES.md": "THIRD_PARTY_NOTICES.md",
}
BUNDLES = {
    "resume": {"main.tex": "src/starter-resume.tex", **NOTICES},
    "cv": {
        "main.tex": "src/cv/starter-cv.tex",
        "res.cls": "src/cv/res.cls",
        **NOTICES,
    },
}
PDF_ASSETS = {
    "resume-example.pdf": ("src/resume.pdf", None),
    "cv-example.pdf": ("src/cv/cv.pdf", None),
    "resume-starter.pdf": ("src/starter-resume.pdf", "resume"),
    "cv-starter.pdf": ("src/cv/starter-cv.pdf", "cv"),
}
ASSET_NAMES = set(PDF_ASSETS) | {f"{name}-template.zip" for name in BUNDLES}


def bundle_contents(archive: Path, sources: dict[str, str]) -> dict[str, bytes]:
    with ZipFile(archive) as bundle:
        names = bundle.namelist()
        if len(names) != len(sources) or set(names) != sources.keys():
            raise ValueError(
                f"{archive.name} has unexpected, missing, or duplicate members"
            )
        contents = {}
        for name, source in sources.items():
            data = bundle.read(name)
            if data != (ROOT / source).read_bytes():
                raise ValueError(f"{archive.name} member {name} differs from {source}")
            contents[name] = data
        return contents


def prepare(output_dir: Path, check_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name in ASSET_NAMES | {MANIFEST}:
        (output_dir / name).unlink(missing_ok=True)
    if check_dir.exists():
        shutil.rmtree(check_dir)

    for name, sources in BUNDLES.items():
        archive = output_dir / f"{name}-template.zip"
        with ZipFile(archive, mode="w") as bundle:
            for member, source in sources.items():
                info = ZipInfo(member)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                bundle.writestr(info, (ROOT / source).read_bytes())

        contents = bundle_contents(archive, sources)
        destination = check_dir / name
        destination.mkdir(parents=True)
        for member, data in contents.items():
            (destination / member).write_bytes(data)


def package() -> None:
    from verify_pdfs import TARGETS, verify

    (DIST / MANIFEST).unlink(missing_ok=True)
    for name, sources in BUNDLES.items():
        archive = DIST / f"{name}-template.zip"
        for member, data in bundle_contents(archive, sources).items():
            if (CHECK_DIR / name / member).read_bytes() != data:
                raise ValueError(
                    f"{archive.name} member {member} differs from the extracted copy"
                )

    contracts = {target.path.relative_to(ROOT).as_posix(): target for target in TARGETS}
    for target in TARGETS:
        verify(target)

    compiled_assets = {}
    for name, (source, bundle) in PDF_ASSETS.items():
        target = contracts[source]
        if bundle is not None:
            target = replace(target, path=CHECK_DIR / bundle / "main.pdf")
            verify(target)
        compiled_assets[name] = target.path

    for name, path in compiled_assets.items():
        shutil.copyfile(path, DIST / name)

    (DIST / MANIFEST).write_text(
        "".join(f"{digest(DIST / name)}  {name}\n" for name in sorted(ASSET_NAMES)),
        encoding="ascii",
    )


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def verify_assets(directory: Path) -> None:
    files = set()
    for path in directory.iterdir():
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"expected a regular file at {path}")
        files.add(path.name)
    expected_files = ASSET_NAMES | {MANIFEST}
    if files != expected_files:
        raise ValueError(
            f"release assets differ from the expected file set. "
            f"Missing: {sorted(expected_files - files)}. "
            f"Unexpected: {sorted(files - expected_files)}."
        )

    checksums = {}
    for line in (directory / MANIFEST).read_text(encoding="ascii").splitlines():
        entry = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if entry is None:
            raise ValueError(f"invalid checksum entry in {MANIFEST}")
        checksum, name = entry.groups()
        if name not in ASSET_NAMES:
            raise ValueError(f"unexpected checksum entry for {name}")
        if name in checksums:
            raise ValueError(f"duplicate checksum entry for {name}")
        checksums[name] = checksum
    if checksums.keys() != ASSET_NAMES:
        missing = sorted(ASSET_NAMES - checksums.keys())
        raise ValueError(f"missing checksum entries for {missing}")

    for name, checksum in checksums.items():
        if digest(directory / name) != checksum:
            raise ValueError(f"checksum mismatch for {name}")
    print(f"verified {len(checksums)} checksums in {directory}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare", help="create and extract the starter ZIPs")
    commands.add_parser("package", help="verify compiled PDFs and write release assets")
    verifier = commands.add_parser("verify", help="check the release asset names and checksums")
    verifier.add_argument("directory", type=Path, nargs="?", default=DIST)
    args = parser.parse_args()

    try:
        if args.command == "prepare":
            prepare(DIST, CHECK_DIR)
        elif args.command == "package":
            package()
        else:
            verify_assets(args.directory)
    except (OSError, ValueError, RuntimeError, BadZipFile) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
