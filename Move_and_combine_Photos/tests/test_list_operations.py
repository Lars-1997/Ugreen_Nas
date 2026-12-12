import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from skripts.functions import list_operations


class RemoveExistingFilesTests(unittest.TestCase):
    def test_removes_matching_content_but_keeps_same_name_with_different_content(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source_directory = root / "source"
            existing_directory = root / "existing"

            duplicate_path = os.path.join("phone_a", "IMG_0001.JPG")
            same_name_different_content_path = os.path.join(
                "phone_b", "IMG_0001.JPG"
            )
            unique_path = os.path.join("phone_b", "IMG_0002.JPG")
            existing_path = os.path.join("archive", "photo.jpg")

            (source_directory / duplicate_path).parent.mkdir(parents=True)
            (source_directory / same_name_different_content_path).parent.mkdir(
                parents=True
            )
            (existing_directory / existing_path).parent.mkdir(parents=True)

            (source_directory / duplicate_path).write_bytes(b"identical photo bytes")
            (source_directory / same_name_different_content_path).write_bytes(
                b"different photo bytes"
            )
            (source_directory / unique_path).write_bytes(b"unique photo bytes")
            (existing_directory / existing_path).write_bytes(b"identical photo bytes")

            files_to_keep = list_operations.remove_existing_files(
                [
                    duplicate_path,
                    same_name_different_content_path,
                    unique_path,
                ],
                [existing_path],
                str(source_directory),
                str(existing_directory),
                {},
                {},
            )

            self.assertEqual(
                files_to_keep,
                [same_name_different_content_path, unique_path],
            )

    def test_hashes_only_files_with_a_size_match(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            source_directory = root / "source"
            existing_directory = root / "existing"

            source_files = {
                "small.jpg": b"a",
                "same_size.jpg": b"abc",
            }
            existing_files = {
                "different_size.jpg": b"12345",
                "same_size.jpg": b"xyz",
            }
            for name, content in source_files.items():
                (source_directory / name).parent.mkdir(parents=True, exist_ok=True)
                (source_directory / name).write_bytes(content)
            for name, content in existing_files.items():
                (existing_directory / name).parent.mkdir(
                    parents=True, exist_ok=True
                )
                (existing_directory / name).write_bytes(content)

            with patch(
                "skripts.functions.list_operations._get_file_hash",
                wraps=list_operations._get_file_hash,
            ) as hash_file:
                files_to_keep = list_operations.remove_existing_files(
                    list(source_files),
                    list(existing_files),
                    str(source_directory),
                    str(existing_directory),
                    {},
                    {},
                )

            self.assertEqual(files_to_keep, list(source_files))
            self.assertEqual(hash_file.call_count, 2)


if __name__ == "__main__":
    unittest.main()
