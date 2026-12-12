import hashlib
import os
import sys

sys.path.append("./.")
from skripts.parameters import get_ignore_file_names


def _get_file_hash(file_path: str, hash_cache: dict[str, str]) -> str:
    normalized_path = os.path.normcase(os.path.abspath(file_path))
    if normalized_path not in hash_cache:
        digest = hashlib.sha256()
        with open(normalized_path, "rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(chunk)
        hash_cache[normalized_path] = digest.hexdigest()
    return hash_cache[normalized_path]


def _get_file_size(file_path: str, size_cache: dict[str, int]) -> int:
    normalized_path = os.path.normcase(os.path.abspath(file_path))
    if normalized_path not in size_cache:
        size_cache[normalized_path] = os.path.getsize(normalized_path)
    return size_cache[normalized_path]


def remove_existing_files(
    list_to_remove: list[str],
    list_to_check: list[str],
    directory_to_remove: str,
    directory_to_check: str,
    hash_cache: dict[str, str],
    size_cache: dict[str, int],
) -> list[str]:
    """
    Removes files whose content matches a same-sized file in list_to_check.
    Args:
        list_to_remove: Relative file paths to filter.
        list_to_check: Relative file paths to compare against.
        directory_to_remove: Root directory for list_to_remove.
        directory_to_check: Root directory for list_to_check.
        hash_cache: Per-run cache of hashes keyed by absolute file path.
        size_cache: Per-run cache of sizes keyed by absolute file path.
    Returns:
        Relative paths from list_to_remove with no content match in list_to_check.
    """
    sizes_to_remove = {
        _get_file_size(os.path.join(directory_to_remove, file), size_cache)
        for file in list_to_remove
    }
    hashes_to_check_by_size: dict[int, set[str]] = {}
    for file in list_to_check:
        file_path = os.path.join(directory_to_check, file)
        file_size = _get_file_size(file_path, size_cache)
        if file_size in sizes_to_remove:
            hashes_to_check_by_size.setdefault(file_size, set()).add(
                _get_file_hash(file_path, hash_cache)
            )

    files_to_keep = []
    for file in list_to_remove:
        file_path = os.path.join(directory_to_remove, file)
        file_size = _get_file_size(file_path, size_cache)
        if (
            file_size not in hashes_to_check_by_size
            or _get_file_hash(file_path, hash_cache)
            not in hashes_to_check_by_size[file_size]
        ):
            files_to_keep.append(file)
    return files_to_keep


def remove_unwanted_folders_from_list(
    list_to_remove_from: list, list_of_folders_to_remove: list
) -> list:
    """
    Removes folders from list_to_remove_from that are present in list_of_folders_to_remove.
    Args:
        list_to_remove_from (list): List of file paths to be checked if they exist in the list_of_folders_to_remove.
        list_of_folders_to_remove (list): List of folder names to check against if they exist in the first list.
    Returns:
        list: A list of file paths from list_to_remove_from that do not have corresponding folder names in list_of_folders_to_remove.
    """
    for entry in list_to_remove_from:
        for folder in list_of_folders_to_remove:
            if folder in entry:
                list_to_remove_from.remove(entry)
                break

    ignore_file_names = get_ignore_file_names()
    for entry in list_to_remove_from:
        for names in ignore_file_names:
            if names in entry:
                list_to_remove_from.remove(entry)
                break
    return list_to_remove_from
