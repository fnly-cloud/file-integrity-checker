import hashlib #hashing algorithms
from pathlib import Path #help with file paths
import json #for reading and writing JSON files
import os
import time

baseline = ""

def calculate_sha256(file_path: Path) -> str:
    file_contents = file_path.read_bytes() #read the file contents as bytes

    file_hash = hashlib.sha256(file_contents) #calculate the SHA256 hash of the file contents
    return file_hash.hexdigest() #return the hash as a hexadecimal string

project_folder = Path(__file__).resolve().parent #get the path to the project folder
test_folder = project_folder / "test_files" #get the path to the test files folder

hashes = {}

def store_hash():
    for file_path in test_folder.iterdir():
        if file_path.is_file():
            hashes[file_path.name] = calculate_sha256(file_path) #store the file name and its SHA256 hash in the dictionary

def store_baseline():
    with open(project_folder / "baseline.json", "w") as f:
        json.dump(hashes, f, indent=4)

def read_baseline():
    global baseline
    with open(project_folder / "baseline.json", "r") as f:
        baseline = json.load(f)
        return baseline

#Compare baseline against current hashes
def compare():
    global baseline
    for filename in hashes:
        if hashes[filename] != baseline[filename]:
            print(f"{filename}: MODIFIED")
        else:
            print(f"{filename}: UNCHANGED")

#Gets current hashes and compares them against baseline
def check_for_changes():
    store_hash()
    read_baseline()
    compare()

    menu()

#Gets current hashes and writes them onto baseline
def change_baseline():
    store_hash()
    read_baseline()
    store_baseline()
    print("Baseline Changed")
    menu()

def menu_reset():
    pass

#Displays the menu used to run the different functions
def menu():
    answer = int(input("Enter [1] to check for changes or enter [2] to change the baseline\nInput: "))
    if answer == 1:
        check_for_changes()
    elif answer == 2:
        change_baseline()
    else:
        print("You must enter [1] or [2]")
        menu()

menu()