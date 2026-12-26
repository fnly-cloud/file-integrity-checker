import hashlib #hashing algorithms
from pathlib import Path #help with file paths
import json #for reading and writing JSON files


def calculate_sha256(file_path: Path) -> str:
    file_contents = file_path.read_bytes() #read the file contents as bytes

    file_hash = hashlib.sha256(file_contents) #calculate the SHA256 hash of the file contents
    return file_hash.hexdigest() #return the hash as a hexadecimal string

project_folder = Path(__file__).resolve().parent #get the path to the project folder
test_folder = project_folder / "test_files" #get the path to the test files folder

current_hashes = {}

def store_hash():
    current_hashes.clear() #removes any old entries in the dictionary

    for file_path in test_folder.iterdir(): #iterates through files in test_folder directory
        if file_path.is_file():
            current_hashes[file_path.name] = calculate_sha256(file_path) #store the file name and its SHA256 hash in the dictionary

def store_baseline():
    with open(project_folder / "baseline.json", "w") as f:
        json.dump(current_hashes, f, indent=4)

def read_baseline():
    #errors need to be handled differently
    try:
        with open(project_folder / "baseline.json", "r") as f:
            return json.load(f)

    except FileNotFoundError:
        print("Baseline not found. Please create one first")
        return None

    except json.JSONDecodeError:
        print("Baseline is corrupted or invalid.")
        return None
    

#Compare baseline against current hashes
def compare(baseline_hashes):
    #check existing files for additions and modifications
    for filename in current_hashes: 
        if filename not in baseline_hashes: 
            print(f"{filename} NEW")
        elif current_hashes[filename] != baseline_hashes[filename]: 
            print(f"{filename} MODIFIED")
        else:
            print(f"{filename} UNCHANGED") 

    #deleted files will only exist in the baseline
    for filename in baseline_hashes:
        if filename not in current_hashes: 
            print(f"{filename} DELETED")

#Compare current file hashes against the stored baseline
def check_for_changes():
    baseline_hashes = read_baseline()

    #stop the comparison if the baseline could not be loaded
    if baseline_hashes is None:
        return

    store_hash()
    compare(baseline_hashes)
    

#Gets current hashes and writes them onto or creates baseline 
def change_baseline():
    baseline_exists = (project_folder / "baseline.json").exists()

    #Confirm before overwriting an existing baseline
    if baseline_exists:
        answer = input("Are you sure? (y/n): ").strip().lower()
        if answer not in ("y", "yes"):
            print("Baseline update cancelled")
            return

    store_hash()
    store_baseline()

    if baseline_exists:
        print("Baseline successfully updated")
    else:
        print("Baseline successfully created")
        
    

#Displays the menu used to run the different functions
def menu():
    while True:
        print("""
============================
   FILE INTEGRITY CHECKER
============================
[1] Check for changes
[2] Create or update baseline
[3] Exit
""")
        answer = input("Select an option: ").strip()

        if answer == "1":
            check_for_changes()
        elif answer == "2":
            change_baseline()
        elif answer == "3":
            print("Exiting.")
            break
        else:
            print("Invalid input. Please enter one of the options shown.")




menu()