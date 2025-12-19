import os
import shutil
import uuid
import json
from pathlib import Path

INPUT_DIR = "input_videos"
OUTPUT_DIR = "ready_to_upload"

def scan_and_process():
    print("Scanning for .mp4 files...")
    if not os.path.exists(INPUT_DIR):
        os.makedirs(INPUT_DIR)
        print(f"Created {INPUT_DIR}")
    
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created {OUTPUT_DIR}")

    files_found = 0
    
    for root, dirs, files in os.walk(INPUT_DIR):
        for file in files:
            if file.lower().endswith(".mp4"):
                files_found += 1
                file_path = os.path.join(root, file)
                process_video(file_path)

    if files_found == 0:
        print("No .mp4 files found in input_videos.")
    else:
        print(f"Processed {files_found} videos.")

def process_video(file_path):
    try:
        # Generate Unique ID
        unique_id = str(uuid.uuid4())
        
        # Original filename without extension
        original_filename = os.path.basename(file_path)
        title = os.path.splitext(original_filename)[0]
        
        # Create destination folder
        dest_folder = os.path.join(OUTPUT_DIR, unique_id)
        os.makedirs(dest_folder, exist_ok=True)
        
        # New file path
        new_filename = f"{unique_id}.mp4"
        dest_path = os.path.join(dest_folder, new_filename)
        
        # Move file
        shutil.move(file_path, dest_path)
        print(f"Moved {original_filename} to {dest_path}")
        
        # Generate Metadata
        metadata = {
            "title": title,
            "description": "Default description",
            "tags": ["python", "tutorial"],
            "schedule_date": "",
            "schedule_time": "",
            "visibility": "private",
            "made_for_kids": False
        }
        
        metadata_path = os.path.join(dest_folder, "metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        print(f"Generated metadata for {unique_id}")
        
    except Exception as e:
        print(f"Error processing {file_path}: {e}")

if __name__ == "__main__":
    scan_and_process()
