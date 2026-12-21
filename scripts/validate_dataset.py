import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = REPO_ROOT / "screenshot_0_thumbnail"
DEFAULT_README = REPO_ROOT / "README.md"
FILENAME_PATTERN = re.compile(r"(?P<app_id>[0-9]+)\.jpg")


@dataclass(frozen=True)
class DatasetStats:
    image_count: int
    min_app_id: int
    max_app_id: int
    max_width: int
    max_height: int


def validate_image(path: Path) -> tuple[int, int]:
    with Image.open(path) as image:
        if image.format != "JPEG":
            raise ValueError(f"expected JPEG, found {image.format or 'unknown format'}")
        dimensions = image.size
        image.verify()
    with Image.open(path) as image:
        image.load()
    return dimensions


def validate_dataset(directory: Path) -> tuple[Optional[DatasetStats], list[str]]:
    if not directory.is_dir():
        return None, [f"{directory}: not a directory"]

    paths = sorted(directory.iterdir(), key=lambda path: path.name)
    if not paths:
        return None, [f"{directory}: no files found"]

    errors = []
    seen_app_ids = {}
    valid_app_ids = []
    max_width = 0
    max_height = 0

    for path in paths:
        match = FILENAME_PATTERN.fullmatch(path.name)
        if not path.is_file() or match is None:
            errors.append(f"{path.name}: expected a file named <appid>.jpg")
            continue

        app_id = int(match.group("app_id"))
        if app_id == 0:
            errors.append(f"{path.name}: App ID must be positive")
            continue
        if app_id in seen_app_ids:
            errors.append(
                f"{path.name}: duplicate App ID {app_id}; already used by {seen_app_ids[app_id]}"
            )
            continue
        seen_app_ids[app_id] = path.name

        try:
            width, height = validate_image(path)
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
            errors.append(f"{path.name}: invalid JPEG ({error})")
            continue

        valid_app_ids.append(app_id)
        max_width = max(max_width, width)
        max_height = max(max_height, height)

    if not valid_app_ids:
        return None, errors or [f"{directory}: no valid images found"]

    stats = DatasetStats(
        image_count=len(valid_app_ids),
        min_app_id=min(valid_app_ids),
        max_app_id=max(valid_app_ids),
        max_width=max_width,
        max_height=max_height,
    )
    return stats, errors


def update_readme(readme_path: Path, stats: DatasetStats) -> None:
    original = readme_path.read_text(encoding="utf-8")
    updated = original
    replacements = [
        (
            "Total images row",
            r"(\| Total images \|)[^|\n]+(\|)",
            f" {stats.image_count:,} ",
        ),
        (
            "App ID range row",
            r"(\| App ID range \|)[^|\n]+(\|)",
            f" {stats.min_app_id:,} – {stats.max_app_id:,} ",
        ),
        (
            "maximum dimensions",
            r"(at most )[0-9]+×[0-9]+( pixels)",
            f"{stats.max_width}×{stats.max_height}",
        ),
    ]

    for label, pattern, value in replacements:
        updated, count = re.subn(
            pattern,
            lambda match, value=value: match.group(1) + value + match.group(2),
            updated,
        )
        if count != 1:
            raise ValueError(f"expected exactly one {label} in {readme_path}")

    if updated != original:
        readme_path.write_text(updated, encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate Steam screenshot filenames, JPEG data, and App IDs."
    )
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DATASET_DIR)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    parser.add_argument(
        "--update-readme",
        action="store_true",
        help="update dataset statistics in the README after successful validation",
    )
    args = parser.parse_args(argv)

    stats, errors = validate_dataset(args.dataset_dir)
    if errors or stats is None:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        print(f"Validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(f"Validated {stats.image_count:,} JPEG images.")
    print(f"App ID range: {stats.min_app_id:,} – {stats.max_app_id:,}")
    print(f"Maximum dimensions: {stats.max_width}×{stats.max_height} pixels")

    if args.update_readme:
        try:
            update_readme(args.readme, stats)
        except (OSError, ValueError) as error:
            print(f"error: could not update README ({error})", file=sys.stderr)
            return 1
        print(f"Updated {args.readme}.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
