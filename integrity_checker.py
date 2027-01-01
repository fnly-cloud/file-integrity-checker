import hashlib #hashing algorithms
from pathlib import Path #help with file paths
import json #for reading and writing JSON files


def calculate_sha256(file_path: Path) -> str:
    file_contents = file_path.read_bytes() #read the file contents as bytes

    file_hash = hashlib.sha256(file_contents) #calculate the SHA256 hash of the file contents
    return file_hash.hexdigest() #return the hash as a hexadecimal string

project_folder = Path(__file__).resolve().parent #get the path to the project folder
test_folder = project_folder / "test_files" #get the path to the test files folder


def scan_files():
    current_hashes = {}

    try:
        for file_path in test_folder.iterdir():
            if file_path.is_file():
                current_hashes[file_path.name] = calculate_sha256(file_path)
        return current_hashes

    except FileNotFoundError as error:
        print(f"File or directory not found: {error.filename}")
        return None

    except PermissionError as error:
        print(f"Permission denied: {error.filename}")
        return None


# Saves current file hashes to the baseline
def save_baseline(current_hashes):
    baseline_file = project_folder / "baseline.json"
    temporary_file = project_folder / "baseline.tmp"

    # Write to a temporary file to protect the existing baseline
    try:
        with open(temporary_file, "w") as f:
            json.dump(current_hashes, f, indent=4)

        temporary_file.replace(baseline_file)
        
        return True

    except OSError as error:
        print(f"Failed to save baseline: {error}")
        return False

    # Delete temp file after it has been used
    finally:
        try:
            temporary_file.unlink(missing_ok=True)

        except OSError as error:
            print(f"Failed to remove temporary file: {error}")
        


# Load stored file hashes from the JSON baseline
def load_baseline():
    try:
        with open(project_folder / "baseline.json", "r") as f:
            baseline_hashes = json.load(f)

        if not validate_baseline(baseline_hashes):
            print("Invalid baseline data structure")
            return None

        return baseline_hashes

    except FileNotFoundError:
        print("Baseline not found. Please create one first")
        return None

    except json.JSONDecodeError:
        print("Baseline is corrupted or invalid.")
        return None

    except OSError:
        print("OS error")
        return None
    

# Compare baseline against current hashes
def compare_hashes(baseline_hashes, current_hashes):
    # Check for files in baseline and test folder
    if not baseline_hashes and not current_hashes:
        print("No files to compare.")
        return

    # Check existing files for additions and modifications
    for filename in current_hashes: 
        if filename not in baseline_hashes: 
            print(f"{filename} NEW")
        elif current_hashes[filename] != baseline_hashes[filename]: 
            print(f"{filename} MODIFIED")
        else:
            print(f"{filename} UNCHANGED") 

    # Deleted files will only exist in the baseline
    for filename in baseline_hashes:
        if filename not in current_hashes: 
            print(f"{filename} DELETED")


# Compare current file hashes against the stored baseline
def check_for_changes():
    baseline_hashes = load_baseline()

    # Stop the comparison if the baseline could not be loaded
    if baseline_hashes is None:
        return

    current_hashes = scan_files()

    # Stop if the file scan failed
    if current_hashes is None:
        return

    compare_hashes(baseline_hashes, current_hashes)
    

# Create or update the baseline using current file hashes 
def change_baseline():
    baseline_exists = (project_folder / "baseline.json").exists()

    # Confirm before overwriting an existing baseline
    if baseline_exists:
        answer = input("Are you sure? (y/n): ").strip().lower()
        if answer not in ("y", "yes"):
            print("Baseline update cancelled")
            return

    current_hashes = scan_files()

    # Prevent an incomplete scan from overwriting the baseline
    if current_hashes is None:
        return
    
    # Stop if the baseline could not be saved
    if not save_baseline(current_hashes):
        return

    if baseline_exists:
        print("Baseline successfully updated")
    else:
        print("Baseline successfully created")


def validate_baseline(baseline_hashes):
    if not isinstance(baseline_hashes, dict):
        return False

    for filename, file_hash in baseline_hashes.items():
        if not isinstance(filename, str) or not filename:
            return False

        if not isinstance(file_hash, str):
            return False

        if len(file_hash) != 64:
            return False

        if not all(character in "0123456789abcdef" for character in file_hash):
            return False
    
    return True

# Displays the menu used to run the different functions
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


if __name__ == "__main__":
    menu()