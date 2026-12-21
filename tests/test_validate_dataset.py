import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.validate_dataset import DatasetStats, update_readme, validate_dataset


def create_image(path: Path, size: tuple[int, int] = (600, 338), image_format: str = "JPEG") -> None:
    Image.new("RGB", size, "black").save(path, format=image_format)


class ValidateDatasetTests(unittest.TestCase):
    def test_valid_dataset_returns_statistics(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            create_image(directory / "10.jpg", (600, 338))
            create_image(directory / "1064000.jpg", (320, 180))

            stats, errors = validate_dataset(directory)

            self.assertEqual(errors, [])
            self.assertEqual(
                stats,
                DatasetStats(
                    image_count=2,
                    min_app_id=10,
                    max_app_id=1064000,
                    max_width=600,
                    max_height=338,
                ),
            )

    def test_invalid_names_and_duplicate_app_ids_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            create_image(directory / "1.jpg")
            create_image(directory / "01.jpg")
            create_image(directory / "0.jpg")
            (directory / "notes.txt").write_text("not an image", encoding="utf-8")

            _, errors = validate_dataset(directory)

            self.assertTrue(any("duplicate App ID 1" in error for error in errors))
            self.assertTrue(any("App ID must be positive" in error for error in errors))
            self.assertTrue(any("notes.txt: expected a file" in error for error in errors))

    def test_corrupt_jpeg_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            (directory / "10.jpg").write_bytes(b"\xff\xd8truncated")

            stats, errors = validate_dataset(directory)

            self.assertIsNone(stats)
            self.assertEqual(len(errors), 1)
            self.assertIn("10.jpg: invalid JPEG", errors[0])

    def test_non_jpeg_data_with_jpg_extension_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            create_image(directory / "10.jpg", image_format="PNG")

            stats, errors = validate_dataset(directory)

            self.assertIsNone(stats)
            self.assertEqual(len(errors), 1)
            self.assertIn("expected JPEG, found PNG", errors[0])


class UpdateReadmeTests(unittest.TestCase):
    def test_dataset_statistics_are_updated(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            readme_path = Path(temporary_directory) / "README.md"
            readme_path.write_text(
                "| Total images | 1 |\n"
                "| App ID range | 1 – 2 |\n"
                "Original images: inconsistent resolution, at most 1×1 pixels.\n",
                encoding="utf-8",
            )
            stats = DatasetStats(
                image_count=33489,
                min_app_id=10,
                max_app_id=1064000,
                max_width=600,
                max_height=338,
            )

            update_readme(readme_path, stats)

            self.assertEqual(
                readme_path.read_text(encoding="utf-8"),
                "| Total images | 33,489 |\n"
                "| App ID range | 10 – 1,064,000 |\n"
                "Original images: inconsistent resolution, at most 600×338 pixels.\n",
            )

    def test_missing_statistics_do_not_modify_readme(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            readme_path = Path(temporary_directory) / "README.md"
            original = "No dataset statistics here.\n"
            readme_path.write_text(original, encoding="utf-8")
            stats = DatasetStats(1, 10, 10, 600, 338)

            with self.assertRaises(ValueError):
                update_readme(readme_path, stats)

            self.assertEqual(readme_path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
