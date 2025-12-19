import preprocessor
import uploader
import os
from colorama import Fore, Style, init

init(autoreset=True)

def main():
    print(f"{Fore.CYAN}YouTube Bulk Upload Automation Tool{Style.RESET_ALL}")
    print("=" * 50)
    
    # Ensure directories exist
    os.makedirs("input_videos", exist_ok=True)
    os.makedirs("ready_to_upload", exist_ok=True)
    
    while True:
        print(f"\n{Fore.YELLOW}Select operation:{Style.RESET_ALL}")
        print("1. Pre-processing (scan input_videos and prepare for upload)")
        print("2. Upload videos (upload to YouTube)")
        print("3. Exit")
        
        choice = input(f"\n{Fore.CYAN}Enter your choice (1-3): {Style.RESET_ALL}").strip()
        
        if choice == "1":
            print(f"\n{Fore.YELLOW}--- Running Pre-Processor ---{Style.RESET_ALL}")
            preprocessor.scan_and_process()
            print(f"{Fore.GREEN}--- Pre-Processor Finished ---{Style.RESET_ALL}")
        
        elif choice == "2":
            print(f"\n{Fore.YELLOW}--- Running YouTube Uploader ---{Style.RESET_ALL}")
            uploader.upload_all_videos()
        
        elif choice == "3":
            print(f"\n{Fore.CYAN}Goodbye!{Style.RESET_ALL}")
            break
        
        else:
            print(f"{Fore.RED}Invalid choice. Please enter 1, 2, or 3.{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
