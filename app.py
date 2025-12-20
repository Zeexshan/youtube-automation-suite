import sys
import os
import threading
import json
import time
from pathlib import Path
import customtkinter as ctk
from colorama import Fore, Style, init

# Import the existing modules
from uploader import YouTubeUploader
from preprocessor import scan_and_process, OUTPUT_DIR, INPUT_DIR

init(autoreset=True)


class TextRedirector(object):
    """Redirects stdout/stderr to a CTk TextBox"""
    def __init__(self, text_widget):
        self.text_widget = text_widget
        
    def write(self, string):
        if string.strip():  # Only insert non-empty strings
            self.text_widget.insert(ctk.END, string)
            self.text_widget.see(ctk.END)  # Auto-scroll to end
            self.text_widget.update()
    
    def flush(self):
        pass


class YouTubeAutomationApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window Configuration
        self.title("YouTube Automation Suite Pro")
        self.geometry("950x700")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        
        # Storage for uploader instance
        self.uploader = None
        
        # Setup GUI
        self.setup_ui()
        
        # Redirect stdout and stderr
        self.redirect_output()
    
    def redirect_output(self):
        """Redirect print statements to the log textbox"""
        sys.stdout = TextRedirector(self.log_textbox)
        sys.stderr = TextRedirector(self.log_textbox)
    
    def setup_ui(self):
        """Build the main UI"""
        # Main container
        main_container = ctk.CTkFrame(self)
        main_container.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
        
        # --- HEADER ---
        header_label = ctk.CTkLabel(
            main_container,
            text="YouTube Bulk Uploader",
            font=("Helvetica", 24, "bold"),
            text_color="#ffffff"
        )
        header_label.pack(pady=(0, 20))
        
        # --- SECTION 1: LOGIN ---
        login_frame = ctk.CTkFrame(main_container, fg_color="#2b2b2b")
        login_frame.pack(fill=ctk.X, pady=(0, 15), padx=0)
        
        section1_label = ctk.CTkLabel(
            login_frame,
            text="Configuration",
            font=("Helvetica", 14, "bold"),
            text_color="#ffffff"
        )
        section1_label.pack(pady=(10, 10), padx=10, anchor="w")
        
        login_button = ctk.CTkButton(
            login_frame,
            text="Login & Save Profile (One-Time)",
            command=self.on_login_click,
            fg_color="#D35400",
            hover_color="#BA4A00",
            text_color="#ffffff",
            height=45,
            font=("Helvetica", 12, "bold")
        )
        login_button.pack(pady=(0, 10), padx=10, fill=ctk.X)
        
        # --- SECTION 2: WORKFLOW ---
        workflow_frame = ctk.CTkFrame(main_container, fg_color="#2b2b2b")
        workflow_frame.pack(fill=ctk.X, pady=(0, 15), padx=0)
        
        section2_label = ctk.CTkLabel(
            workflow_frame,
            text="Workflow",
            font=("Helvetica", 14, "bold"),
            text_color="#ffffff"
        )
        section2_label.pack(pady=(10, 10), padx=10, anchor="w")
        
        # Button container
        button_container = ctk.CTkFrame(workflow_frame, fg_color="transparent")
        button_container.pack(fill=ctk.X, padx=10, pady=(0, 10))
        
        # Button A: Process Raw Files
        process_button = ctk.CTkButton(
            button_container,
            text="1. Process Raw Files",
            command=self.on_process_click,
            fg_color="#3498DB",
            hover_color="#2980B9",
            text_color="#ffffff",
            height=50,
            font=("Helvetica", 12, "bold")
        )
        process_button.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=(0, 7))
        
        # Button B: Start Bulk Upload
        upload_button = ctk.CTkButton(
            button_container,
            text="2. Start Bulk Upload",
            command=self.on_upload_click,
            fg_color="#27AE60",
            hover_color="#1E8449",
            text_color="#ffffff",
            height=50,
            font=("Helvetica", 12, "bold")
        )
        upload_button.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=(7, 0))
        
        # --- LOG SECTION ---
        log_label = ctk.CTkLabel(
            main_container,
            text="Activity Log",
            font=("Helvetica", 12, "bold"),
            text_color="#ffffff"
        )
        log_label.pack(pady=(15, 5), anchor="w")
        
        self.log_textbox = ctk.CTkTextbox(
            main_container,
            height=300,
            font=("Courier", 10),
            fg_color="#1a1a1a",
            text_color="#00ff00",
            border_color="#444444",
            border_width=1
        )
        self.log_textbox.pack(fill=ctk.BOTH, expand=True, padx=0, pady=0)
        self.log_textbox.configure(state=ctk.NORMAL)
    
    def on_login_click(self):
        """Handle Login button click"""
        thread = threading.Thread(target=self.perform_login, daemon=True)
        thread.start()
    
    def perform_login(self):
        """Perform login in a separate thread"""
        try:
            print(f"{Fore.CYAN}Initializing YouTube Uploader...{Style.RESET_ALL}")
            self.uploader = YouTubeUploader()
            
            print(f"{Fore.CYAN}Setting up Chrome driver...{Style.RESET_ALL}")
            self.uploader.setup_driver()
            
            print(f"{Fore.CYAN}Checking login status...{Style.RESET_ALL}")
            self.uploader.check_login()
            
            print(f"{Fore.GREEN}Login process completed! Profile saved.{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error during login: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()
    
    def on_process_click(self):
        """Handle Process Raw Files button click"""
        thread = threading.Thread(target=self.perform_processing, daemon=True)
        thread.start()
    
    def perform_processing(self):
        """Process raw files in a separate thread"""
        try:
            print(f"{Fore.CYAN}\n--- Starting File Processing ---{Style.RESET_ALL}")
            
            # Ensure directories exist
            os.makedirs(INPUT_DIR, exist_ok=True)
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            
            # Run the preprocessor
            scan_and_process()
            
            print(f"{Fore.GREEN}--- File Processing Complete ---{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error during processing: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()
    
    def on_upload_click(self):
        """Handle Start Bulk Upload button click"""
        thread = threading.Thread(target=self.perform_upload, daemon=True)
        thread.start()
    
    def perform_upload(self):
        """Perform bulk upload in a separate thread"""
        try:
            print(f"{Fore.CYAN}\n--- Starting Bulk Upload ---{Style.RESET_ALL}")
            
            # Initialize uploader if not already done
            if self.uploader is None:
                print(f"{Fore.CYAN}Initializing YouTube Uploader...{Style.RESET_ALL}")
                self.uploader = YouTubeUploader()
                self.uploader.setup_driver()
                
                print(f"{Fore.CYAN}Checking login status...{Style.RESET_ALL}")
                if not self.uploader.check_login():
                    print(f"{Fore.RED}Login check failed. Please try again.{Style.RESET_ALL}")
                    return
            
            # Scan ready_to_upload directory
            if not os.path.exists(OUTPUT_DIR):
                print(f"{Fore.YELLOW}No ready_to_upload directory found.{Style.RESET_ALL}")
                return
            
            # Get all folders in ready_to_upload
            folders = [f for f in os.listdir(OUTPUT_DIR) if os.path.isdir(os.path.join(OUTPUT_DIR, f))]
            
            if not folders:
                print(f"{Fore.YELLOW}No videos found in ready_to_upload folder.{Style.RESET_ALL}")
                return
            
            print(f"{Fore.CYAN}Found {len(folders)} video(s) to upload.{Style.RESET_ALL}")
            
            # Upload each video
            for idx, folder in enumerate(folders, 1):
                print(f"\n{Fore.YELLOW}--- Uploading Video {idx}/{len(folders)} ---{Style.RESET_ALL}")
                
                folder_path = os.path.join(OUTPUT_DIR, folder)
                
                # Find .mp4 file and metadata.json
                video_file = None
                metadata = {}
                
                for file in os.listdir(folder_path):
                    if file.endswith(".mp4"):
                        video_file = os.path.join(folder_path, file)
                    elif file == "metadata.json":
                        with open(os.path.join(folder_path, file), 'r') as f:
                            metadata = json.load(f)
                
                if video_file and metadata:
                    print(f"{Fore.CYAN}Uploading: {video_file}{Style.RESET_ALL}")
                    success = self.uploader.upload_video(video_file, metadata)
                    
                    if success:
                        print(f"{Fore.GREEN}Video uploaded successfully!{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}Failed to upload video. Continuing...{Style.RESET_ALL}")
                    
                    # Delay between uploads
                    time.sleep(2)
                else:
                    print(f"{Fore.RED}Missing video or metadata in {folder}. Skipping.{Style.RESET_ALL}")
            
            print(f"\n{Fore.GREEN}--- Bulk Upload Complete ---{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error during upload: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    app = YouTubeAutomationApp()
    app.mainloop()
