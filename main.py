import preprocessor
import os

def main():
    print("Starting YouTube Bulk Upload Automation Tool...")
    
    # Ensure directories exist
    os.makedirs("input_videos", exist_ok=True)
    os.makedirs("ready_to_upload", exist_ok=True)
    
    # Run pre-processor
    print("\n--- Running Pre-Processor ---")
    preprocessor.scan_and_process()
    print("--- Pre-Processor Finished ---\n")

if __name__ == "__main__":
    main()
