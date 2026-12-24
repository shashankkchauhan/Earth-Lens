"""Stream selected BigEarthNet-S2 TIFFs from Zenodo without saving the full archive.

Run from the repository root:
    python scripts/remote_selective_extract.py --pilot-size 5
    python scripts/remote_selective_extract.py --pilot-size 20
    python scripts/remote_selective_extract.py --all

The TAR is read sequentially, so network transfer can be large even when only
a small number of members are written locally.
"""
from __future__ import annotations

import argparse
import os
import sys
import tarfile
from pathlib import Path, PurePosixPath

import pandas as pd
import requests
import zstandard as zstd

ZENODO_URL = (
    "https://zenodo.org/records/10891137/files/"
    "BigEarthNet-S2.tar.zst?download=1"
)
BANDS = [
    "B01", "B02", "B03", "B04", "B05", "B06",
    "B07", "B08", "B8A", "B09", "B11", "B12",
]

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
META_DIR = DATA_DIR / "metadata"
RAW_DIR = DATA_DIR / "raw" / "sentinel2"
TEMP_DIR = DATA_DIR / "temp"

SELECTED_CSV = META_DIR / "selected_patches.csv"
LOOKUP_CSV = META_DIR / "archive_lookup.csv"
PILOT_CSV = META_DIR / "pilot_patches.csv"
REPORT_CSV = META_DIR / "remote_extraction_report.csv"
GIB = 1024 ** 3


def folder_size(path: Path) -> int:
    total = 0
    if not path.exists():
        return total
    for item in path.rglob("*"):
        try:
            if item.is_file():
                total += item.stat().st_size
        except OSError:
            pass
    return total


def norm_tar_path(value: str) -> str:
    return PurePosixPath(value.strip()).as_posix().lstrip("./")


def parse_labels(value) -> set[str]:
    import ast

    if isinstance(value, list):
        return set(map(str, value))
    if pd.isna(value):
        return set()
    try:
        parsed = ast.literal_eval(str(value))
        if isinstance(parsed, (list, tuple, set)):
            return set(map(str, parsed))
    except (ValueError, SyntaxError):
        pass
    return {str(value)}


def choose_pilot(df: pd.DataFrame, count: int) -> pd.DataFrame:
    required = {"patch_id", "country", "labels"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"selected_patches.csv missing columns: {sorted(missing)}")

    df = df.drop_duplicates("patch_id").copy()
    if "split" in df:
        df = df[df["split"].astype(str).str.lower() == "train"]
    df = df.sort_values(["country", "patch_id"]).reset_index(drop=True)

    candidates = []
    for country, group in df.groupby("country", sort=True):
        idx = max(
            group.index,
            key=lambda i: len(parse_labels(df.at[i, "labels"])),
        )
        candidates.append(
            (len(parse_labels(df.at[idx, "labels"])), str(country), idx)
        )
    candidates.sort(key=lambda item: (-item[0], item[1]))

    chosen = [item[2] for item in candidates[:count]]
    covered = set()
    for idx in chosen:
        covered |= parse_labels(df.at[idx, "labels"])

    while len(chosen) < min(count, len(df)):
        remaining = [i for i in df.index if i not in chosen]
        if not remaining:
            break
        idx = max(
            remaining,
            key=lambda i: (
                len(parse_labels(df.at[i, "labels"]) - covered),
                -sum(df.at[j, "country"] == df.at[i, "country"] for j in chosen),
                str(df.at[i, "patch_id"]),
            ),
        )
        chosen.append(idx)
        covered |= parse_labels(df.at[idx, "labels"])

    return df.loc[chosen].head(count).copy()


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--pilot-size", type=int, default=5)
    group.add_argument(
        "--all",
        action="store_true",
        help="Attempt all selected training patches, subject to the storage cap.",
    )
    parser.add_argument(
        "--limit-gib",
        type=float,
        default=4.5,
        help="Maximum total data/ size in GiB (default: 4.5).",
    )
    parser.add_argument("--url", default=ZENODO_URL)
    args = parser.parse_args()

    if not SELECTED_CSV.is_file() or not LOOKUP_CSV.is_file():
        raise FileNotFoundError(
            "Missing data/metadata/selected_patches.csv or archive_lookup.csv"
        )
    if args.limit_gib <= 0:
        raise ValueError("--limit-gib must be greater than zero")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    selected = pd.read_csv(SELECTED_CSV)
    if args.all:
        pilot = selected.drop_duplicates("patch_id").copy()
        if "split" in pilot:
            pilot = pilot[pilot["split"].astype(str).str.lower() == "train"]
    else:
        if args.pilot_size < 1:
            raise ValueError("--pilot-size must be >= 1")
        pilot = choose_pilot(selected, args.pilot_size)

    if pilot.empty:
        raise RuntimeError("No patches selected for extraction.")
    pilot.to_csv(PILOT_CSV, index=False)
    patch_ids = set(pilot["patch_id"].astype(str))

    lookup = pd.read_csv(LOOKUP_CSV, dtype=str).fillna("")
    required_columns = {"patch_id", "product_id", "band", "archive_path"}
    if not required_columns.issubset(lookup.columns):
        raise ValueError(f"archive_lookup.csv must contain {sorted(required_columns)}")
    lookup = lookup[lookup["patch_id"].astype(str).isin(patch_ids)].copy()

    expected: dict[str, tuple[str, str]] = {}
    seen_pairs = set()
    for row in lookup.itertuples(index=False):
        patch_id, band = str(row.patch_id), str(row.band)
        if band not in BANDS:
            raise ValueError(f"Unexpected band {band} for {patch_id}")
        pair = (patch_id, band)
        if pair in seen_pairs:
            raise ValueError(f"Duplicate lookup pair: {pair}")
        seen_pairs.add(pair)
        member_path = norm_tar_path(str(row.archive_path))
        if member_path in expected:
            raise ValueError(f"Duplicate TAR path: {member_path}")
        expected[member_path] = pair

    required_pairs = {(patch_id, band) for patch_id in patch_ids for band in BANDS}
    if seen_pairs != required_pairs:
        missing = required_pairs - seen_pairs
        extra = seen_pairs - required_pairs
        raise ValueError(
            f"Lookup mismatch. Missing pairs={len(missing)}, extra pairs={len(extra)}"
        )

    limit_bytes = int(args.limit_gib * GIB)
    baseline = folder_size(DATA_DIR)
    if baseline >= limit_bytes:
        raise RuntimeError(
            f"data/ already uses {baseline / GIB:.2f} GiB, at/above "
            f"the {args.limit_gib:.2f} GiB extraction ceiling."
        )

    print(f"Project: {ROOT}")
    print(f"Remote source: {args.url}")
    print(f"Selected patches: {len(patch_ids)}")
    print(f"Expected TIFF members: {len(expected)}")
    print(f"Existing data/ usage: {baseline / GIB:.3f} GiB")
    print(f"Maximum data/ usage: {args.limit_gib:.2f} GiB")
    print("Streaming archive; the compressed archive is not saved locally.")
    print("The remote TAR is processed sequentially; network transfer may be substantial.")

    found = set()
    extracted_bytes = 0
    report_rows = []
    headers = {
        "User-Agent": "EarthLens-selective-dataset-acquisition/1.0",
        "Accept-Encoding": "identity",
    }

    with requests.get(
        args.url, headers=headers, stream=True, timeout=(30, 180)
    ) as response:
        response.raise_for_status()
        response.raw.decode_content = False
        print("HTTP status:", response.status_code)
        print("Content-Length:", response.headers.get("Content-Length", "unknown"))
        print("Accept-Ranges:", response.headers.get("Accept-Ranges", "not advertised"))

        dctx = zstd.ZstdDecompressor()
        with dctx.stream_reader(response.raw, read_size=8 * 1024 * 1024) as reader:
            with tarfile.open(fileobj=reader, mode="r|") as archive:
                for member in archive:
                    if not member.isfile():
                        continue
                    member_name = norm_tar_path(member.name)
                    target = expected.get(member_name)
                    if target is None:
                        continue

                    patch_id, band = target
                    if (patch_id, band) in found:
                        raise RuntimeError(f"Duplicate archive member: {member_name}")
                    if "/" in patch_id or "\\" in patch_id or ".." in patch_id:
                        raise ValueError(f"Unsafe patch ID: {patch_id}")

                    output_dir = RAW_DIR / patch_id
                    output_dir.mkdir(parents=True, exist_ok=True)
                    final_path = output_dir / f"{band}.tif"
                    part_path = TEMP_DIR / f"{patch_id}_{band}.tif.part"
                    source = archive.extractfile(member)
                    if source is None:
                        raise RuntimeError(f"Cannot read TAR member: {member_name}")

                    member_size = 0
                    try:
                        with source, part_path.open("wb") as output:
                            while True:
                                chunk = source.read(1024 * 1024)
                                if not chunk:
                                    break
                                output.write(chunk)
                                member_size += len(chunk)
                                extracted_bytes += len(chunk)
                                if baseline + extracted_bytes > limit_bytes:
                                    raise RuntimeError(
                                        "Storage ceiling reached; partial file will be removed."
                                    )
                        if member_size == 0:
                            raise RuntimeError(f"Empty TAR member: {member_name}")
                        os.replace(part_path, final_path)
                    except Exception:
                        part_path.unlink(missing_ok=True)
                        raise

                    found.add((patch_id, band))
                    report_rows.append({
                        "patch_id": patch_id,
                        "band": band,
                        "archive_path": member_name,
                        "output_path": str(final_path.relative_to(ROOT)),
                        "bytes": member_size,
                        "status": "extracted",
                    })
                    print(
                        f"[{len(found)}/{len(expected)}] {patch_id} {band} "
                        f"({member_size / 1024:.1f} KiB)"
                    )
                    if len(found) == len(expected):
                        print("All requested members found; stopping remote stream.")
                        break

    missing_pairs = required_pairs - found
    for patch_id, band in sorted(missing_pairs):
        report_rows.append({
            "patch_id": patch_id,
            "band": band,
            "archive_path": "",
            "output_path": "",
            "bytes": 0,
            "status": "not_found_before_stream_end",
        })

    pd.DataFrame(report_rows).to_csv(REPORT_CSV, index=False)
    used = folder_size(DATA_DIR)
    print("\n--- REMOTE EXTRACTION SUMMARY ---")
    print(f"Extracted: {len(found)} / {len(required_pairs)} TIFFs")
    print("Missing:", len(missing_pairs))
    print(f"Extracted bytes: {extracted_bytes / 1024**2:.1f} MiB")
    print(f"Current data/ usage: {used / GIB:.3f} GiB")
    print("Patch list:", PILOT_CSV)
    print("Report:", REPORT_CSV)

    if missing_pairs:
        print("INCOMPLETE: some requested members were not encountered.")
        return 2
    print("SUCCESS: all requested TIFFs were extracted.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        raise
