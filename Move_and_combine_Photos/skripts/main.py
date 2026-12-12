from functions.os_operations import *
from functions.list_operations import *
import datetime
import time


##############################################################
###    Set the paths to the directories you want to read   ###
##############################################################
source_1 = "/app/skripts/image_folders/images_source_1"
source_2 = "/app/skripts/image_folders/images_source_2"
target = "/app/skripts/image_folders/images_target"

while True:
    now = datetime.datetime.now()
    if now.hour == 10 and now.minute == 0:
        ##############################################################
        ###       Read all files from the specified directory      ###
        ##############################################################
        # Files in the first source directory
        files_1 = read_all_files(source_1)

        # Files in the second source directory
        files_2 = read_all_files(source_2)

        # Files in the target directory
        files_3 = read_all_files(target)

        ##############################################################
        ###         Remove folders from the list of files          ###
        ##############################################################
        # Only neccessary in the foldes where the original files are stored
        # For the first source directory
        folders_to_remove_1 = read_all_folders_to_be_ignored(source_1)
        remove_unwanted_folders_from_list(files_1, folders_to_remove_1)

        # For the second source directory
        folders_to_remove_2 = read_all_folders_to_be_ignored(source_2)
        remove_unwanted_folders_from_list(files_2, folders_to_remove_2)

        ##############################################################
        ###         Remove the files, that are in duplicated,      ###
        ###             followed by already existing file          ###
        ##############################################################
        hash_cache: dict[str, str] = {}
        size_cache: dict[str, int] = {}

        # Keep source_2 copies in preference to matching source_1 copies
        files_1_cleaned = remove_existing_files(
            files_1, files_2, source_1, source_2, hash_cache, size_cache
        )
        # Keep files already present in the target
        files_1_cleaned = remove_existing_files(
            files_1_cleaned, files_3, source_1, target, hash_cache, size_cache
        )
        files_2_cleaned = remove_existing_files(
            files_2, files_3, source_2, target, hash_cache, size_cache
        )

        ##############################################################
        ###           Finally move the files to the target         ###
        ##############################################################
        # Copy files from source_1 to target
        copy_files(files_1_cleaned, source_1, target)
        copy_files(files_2_cleaned, source_2, target)

        # Check Results
        files_3 = read_all_files(target)

        time.sleep(60)
    elif now.minute % 15 == 0:
        print(f"Service Check: It is {now}")
        time.sleep(60-now.second)
    else:
        time.sleep(60)
