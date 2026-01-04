import hashlib
import os
import json
from datetime import datetime

HASH_FILE = "file_hashes.json"
LOG_FILE = "integrity_log.txt"

def calculate_hash(file_path):
    sha256 = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            while chunk := f.read(4096):
                sha256.update(chunk)
        return sha256.hexdigest()
    except:
        return None

def load_hashes():
    if os.path.exists(HASH_FILE):
        with open(HASH_FILE, "r") as f:
            return json.load(f)
    return {}

def save_hashes(hashes):
    with open(HASH_FILE, "w") as f:
        json.dump(hashes, f, indent=4)

def log_event(message):
    with open(LOG_FILE, "a") as log:
        log.write(f"{datetime.now()} - {message}\n")

def monitor_folder(folder_path):
    old_hashes = load_hashes()
    new_hashes = {}

    for root, _, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            file_hash = calculate_hash(file_path)
            if file_hash:
                new_hashes[file_path] = file_hash

                if file_path not in old_hashes:
                    log_event(f"NEW FILE detected: {file_path}")
                elif old_hashes[file_path] != file_hash:
                    log_event(f"MODIFIED FILE detected: {file_path}")

    for file_path in old_hashes:
        if file_path not in new_hashes:
            log_event(f"DELETED FILE detected: {file_path}")

    save_hashes(new_hashes)
    print("✅ Monitoring completed. Check integrity_log.txt")

if __name__ == "__main__":
    folder_path = input("Enter folder path to monitor: ")
    if os.path.isdir(folder_path):
        monitor_folder(folder_path)
    else:
        print("Invalid folder path.")
