import sys
import os
import threading
import json
import time
import subprocess
from pathlib import Path
import customtkinter as ctk
from colorama import Fore, Style, init

# Import the existing modules
from uploader import YouTubeUploader
from preprocessor import scan_and_process, OUTPUT_DIR, INPUT_DIR
from templates_manager import TemplateManager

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
        
        # Initialize Template Manager
        self.template_manager = TemplateManager()
        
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
        
        # --- SECTION 2: INPUT MANAGEMENT ---
        workflow_frame = ctk.CTkFrame(main_container, fg_color="#2b2b2b")
        workflow_frame.pack(fill=ctk.X, pady=(0, 15), padx=0)
        
        section2_label = ctk.CTkLabel(
            workflow_frame,
            text="Input Management",
            font=("Helvetica", 14, "bold"),
            text_color="#ffffff"
        )
        section2_label.pack(pady=(10, 10), padx=10, anchor="w")
        
        # Button container
        button_container = ctk.CTkFrame(workflow_frame, fg_color="transparent")
        button_container.pack(fill=ctk.X, padx=10, pady=(0, 10))
        
        # Button A: Open Input Folder
        open_folder_button = ctk.CTkButton(
            button_container,
            text="📂 Open Input Folder\nStep 1: Open Folder & Drop Files",
            command=self.on_open_input_folder,
            fg_color="#3498DB",
            hover_color="#2980B9",
            text_color="#ffffff",
            height=50,
            font=("Helvetica", 11, "bold")
        )
        open_folder_button.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=(0, 7))
        
        # Button B: Process & Import
        process_button = ctk.CTkButton(
            button_container,
            text="⚡ Process & Import",
            command=self.on_process_click,
            fg_color="#27AE60",
            hover_color="#1E8449",
            text_color="#ffffff",
            height=50,
            font=("Helvetica", 12, "bold")
        )
        process_button.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=(7, 0))
        
        # --- SECTION 3: VIDEO DASHBOARD ---
        dashboard_label = ctk.CTkLabel(
            main_container,
            text="Ready to Upload",
            font=("Helvetica", 12, "bold"),
            text_color="#ffffff"
        )
        dashboard_label.pack(pady=(10, 5), anchor="w")
        
        # Scrollable frame for video list
        self.dashboard_scrollable = ctk.CTkScrollableFrame(
            main_container,
            fg_color="#1a1a1a",
            height=200
        )
        self.dashboard_scrollable.pack(fill=ctk.BOTH, expand=True, pady=(0, 15))
        
        # --- LOG SECTION ---
        log_label = ctk.CTkLabel(
            main_container,
            text="Activity Log",
            font=("Helvetica", 12, "bold"),
            text_color="#ffffff"
        )
        log_label.pack(pady=(5, 5), anchor="w")
        
        self.log_textbox = ctk.CTkTextbox(
            main_container,
            height=100,
            font=("Courier", 9),
            fg_color="#0a0a0a",
            text_color="#00ff00",
            border_color="#444444",
            border_width=1
        )
        self.log_textbox.pack(fill=ctk.BOTH, expand=True, padx=0, pady=0)
        self.log_textbox.configure(state=ctk.NORMAL)
        
        # Initial dashboard refresh
        self.refresh_dashboard()
    
    def on_open_input_folder(self):
        """Open the input_videos directory"""
        try:
            os.makedirs(INPUT_DIR, exist_ok=True)
            
            # Open folder based on OS
            if sys.platform == "win32":
                os.startfile(os.path.abspath(INPUT_DIR))
            elif sys.platform == "darwin":
                subprocess.call(['open', os.path.abspath(INPUT_DIR)])
            else:
                subprocess.call(['xdg-open', os.path.abspath(INPUT_DIR)])
            
            print(f"{Fore.GREEN}Opened input folder: {os.path.abspath(INPUT_DIR)}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error opening folder: {e}{Style.RESET_ALL}")
    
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
        """Handle Process & Import button click"""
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
            
            # Refresh dashboard after processing
            self.refresh_dashboard()
        except Exception as e:
            print(f"{Fore.RED}Error during processing: {e}{Style.RESET_ALL}")
            import traceback
            traceback.print_exc()
    
    def refresh_dashboard(self):
        """Refresh the video dashboard list"""
        # Clear existing items
        for widget in self.dashboard_scrollable.winfo_children():
            widget.destroy()
        
        # Ensure output directory exists
        if not os.path.exists(OUTPUT_DIR):
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            print(f"Created {OUTPUT_DIR}")
            return
        
        # Get all video folders
        video_folders = [f for f in os.listdir(OUTPUT_DIR) if os.path.isdir(os.path.join(OUTPUT_DIR, f))]
        
        if not video_folders:
            empty_label = ctk.CTkLabel(
                self.dashboard_scrollable,
                text="No videos ready to upload",
                text_color="#888888",
                font=("Helvetica", 11)
            )
            empty_label.pack(pady=20)
            return
        
        # Create rows for each video
        for folder in video_folders:
            folder_path = os.path.join(OUTPUT_DIR, folder)
            
            # Load metadata
            metadata_path = os.path.join(folder_path, "metadata.json")
            title = folder
            status = "Pending"
            
            if os.path.exists(metadata_path):
                try:
                    with open(metadata_path, 'r') as f:
                        metadata = json.load(f)
                        title = metadata.get("title", folder)
                        status = metadata.get("status", "Pending")
                except (json.JSONDecodeError, IOError):
                    pass
            
            # Truncate title to 40 chars
            display_title = title[:40] + "..." if len(title) > 40 else title
            
            # Create row frame
            row_frame = ctk.CTkFrame(self.dashboard_scrollable, fg_color="#2b2b2b")
            row_frame.pack(fill=ctk.X, padx=5, pady=5)
            
            # Grid layout
            row_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
            
            # Title label
            title_label = ctk.CTkLabel(
                row_frame,
                text=display_title,
                font=("Helvetica", 11),
                text_color="#ffffff"
            )
            title_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
            
            # Status label
            status_label = ctk.CTkLabel(
                row_frame,
                text=status,
                font=("Helvetica", 10),
                text_color="#888888"
            )
            status_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            
            # Edit button
            edit_button = ctk.CTkButton(
                row_frame,
                text="✏️ Edit",
                command=lambda fp=folder_path, fn=folder: self.open_editor(fp, fn),
                fg_color="#3498DB",
                hover_color="#2980B9",
                width=80,
                height=32,
                font=("Helvetica", 10)
            )
            edit_button.grid(row=0, column=2, padx=2, pady=5)
            
            # Delete button
            delete_button = ctk.CTkButton(
                row_frame,
                text="❌ Delete",
                command=lambda fp=folder_path: self.delete_video(fp),
                fg_color="#E74C3C",
                hover_color="#C0392B",
                width=80,
                height=32,
                font=("Helvetica", 10)
            )
            delete_button.grid(row=0, column=3, padx=2, pady=5)
    
    def delete_video(self, folder_path):
        """Delete a video folder"""
        try:
            import shutil
            shutil.rmtree(folder_path)
            print(f"{Fore.GREEN}Deleted: {os.path.basename(folder_path)}{Style.RESET_ALL}")
            self.refresh_dashboard()
        except Exception as e:
            print(f"{Fore.RED}Error deleting video: {e}{Style.RESET_ALL}")
    
    def open_editor(self, folder_path, folder_name):
        """Open the editor popup for a video"""
        editor = EditorPopup(self, folder_path, folder_name, self.template_manager)
    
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


class EditorPopup(ctk.CTkToplevel):
    """Popup window for editing video metadata"""
    
    def __init__(self, parent, folder_path, folder_name, template_manager):
        super().__init__(parent)
        
        self.title("Edit Video Metadata")
        self.geometry("500x600")
        
        self.folder_path = folder_path
        self.folder_name = folder_name
        self.template_manager = template_manager
        self.parent = parent
        
        # Load metadata
        self.metadata_path = os.path.join(folder_path, "metadata.json")
        self.metadata = self.load_metadata()
        
        # Build UI
        self.setup_ui()
    
    def load_metadata(self):
        """Load metadata from file"""
        try:
            if os.path.exists(self.metadata_path):
                with open(self.metadata_path, 'r') as f:
                    return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
        
        # Default metadata
        return {
            "title": self.folder_name,
            "description": "",
            "tags": [],
            "visibility": "private"
        }
    
    def setup_ui(self):
        """Build the editor UI"""
        # Main container
        container = ctk.CTkFrame(self)
        container.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
        
        # Title Entry
        title_label = ctk.CTkLabel(container, text="Title:", font=("Helvetica", 11, "bold"))
        title_label.pack(anchor="w", pady=(0, 5))
        
        self.title_entry = ctk.CTkEntry(container)
        self.title_entry.pack(fill=ctk.X, pady=(0, 10))
        self.title_entry.insert(0, self.metadata.get("title", ""))
        
        # Template Dropdown
        template_label = ctk.CTkLabel(container, text="Load Template:", font=("Helvetica", 11, "bold"))
        template_label.pack(anchor="w", pady=(0, 5))
        
        template_names = self.template_manager.get_template_names()
        self.template_dropdown = ctk.CTkComboBox(
            container,
            values=template_names if template_names else ["No templates"],
            command=self.on_template_select
        )
        self.template_dropdown.pack(fill=ctk.X, pady=(0, 10))
        
        # Description Box
        desc_label = ctk.CTkLabel(container, text="Description:", font=("Helvetica", 11, "bold"))
        desc_label.pack(anchor="w", pady=(0, 5))
        
        self.desc_textbox = ctk.CTkTextbox(container, height=100)
        self.desc_textbox.pack(fill=ctk.X, pady=(0, 10))
        self.desc_textbox.insert(ctk.END, self.metadata.get("description", ""))
        
        # Tags Entry
        tags_label = ctk.CTkLabel(container, text="Tags (comma-separated):", font=("Helvetica", 11, "bold"))
        tags_label.pack(anchor="w", pady=(0, 5))
        
        self.tags_entry = ctk.CTkEntry(container)
        self.tags_entry.pack(fill=ctk.X, pady=(0, 10))
        tags_str = ", ".join(self.metadata.get("tags", []))
        self.tags_entry.insert(0, tags_str)
        
        # Visibility Dropdown
        visibility_label = ctk.CTkLabel(container, text="Visibility:", font=("Helvetica", 11, "bold"))
        visibility_label.pack(anchor="w", pady=(0, 5))
        
        self.visibility_dropdown = ctk.CTkComboBox(
            container,
            values=["Private", "Public", "Unlisted"]
        )
        self.visibility_dropdown.pack(fill=ctk.X, pady=(0, 10))
        self.visibility_dropdown.set(self.metadata.get("visibility", "Private").capitalize())
        
        # Button container
        button_container = ctk.CTkFrame(container, fg_color="transparent")
        button_container.pack(fill=ctk.X, pady=(10, 0))
        
        # Save as Template button
        save_template_btn = ctk.CTkButton(
            button_container,
            text="💾 Save as Template",
            command=self.save_as_template,
            fg_color="#9B59B6",
            hover_color="#8E44AD",
            height=35,
            font=("Helvetica", 10)
        )
        save_template_btn.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=(0, 5))
        
        # Save Video button
        save_video_btn = ctk.CTkButton(
            button_container,
            text="✓ Save Video",
            command=self.save_video,
            fg_color="#27AE60",
            hover_color="#1E8449",
            height=35,
            font=("Helvetica", 10)
        )
        save_video_btn.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=(5, 0))
    
    def on_template_select(self, selection):
        """Handle template selection"""
        if selection == "No templates":
            return
        
        template = self.template_manager.get_template(selection)
        if template:
            self.desc_textbox.delete("1.0", ctk.END)
            self.desc_textbox.insert(ctk.END, template.get("description", ""))
            
            tags_str = ", ".join(template.get("tags", []))
            self.tags_entry.delete(0, ctk.END)
            self.tags_entry.insert(0, tags_str)
            
            self.visibility_dropdown.set(template.get("visibility", "Private").capitalize())
    
    def save_as_template(self):
        """Save current settings as a template"""
        # Create a dialog for template name
        dialog = ctk.CTkInputDialog(
            text="Enter template name:",
            title="Save as Template"
        )
        template_name = dialog.get_input()
        
        if not template_name:
            return
        
        # Check if template exists
        existing = self.template_manager.get_template(template_name)
        if existing:
            # Confirm overwrite
            response = ctk.CTkInputDialog(
                text=f"Template '{template_name}' already exists. Overwrite?",
                title="Confirm Overwrite"
            )
            if response.get_input().lower() not in ["yes", "y"]:
                return
        
        # Save template
        template_data = {
            "description": self.desc_textbox.get("1.0", ctk.END).strip(),
            "tags": [t.strip() for t in self.tags_entry.get().split(",") if t.strip()],
            "visibility": self.visibility_dropdown.get().lower()
        }
        
        if self.template_manager.save_template(template_name, template_data):
            print(f"{Fore.GREEN}Template '{template_name}' saved!{Style.RESET_ALL}")
    
    def save_video(self):
        """Save video metadata and close"""
        # Prepare metadata
        metadata = {
            "title": self.title_entry.get(),
            "description": self.desc_textbox.get("1.0", ctk.END).strip(),
            "tags": [t.strip() for t in self.tags_entry.get().split(",") if t.strip()],
            "visibility": self.visibility_dropdown.get().lower(),
            "schedule_date": self.metadata.get("schedule_date", ""),
            "schedule_time": self.metadata.get("schedule_time", ""),
            "made_for_kids": self.metadata.get("made_for_kids", False)
        }
        
        # Write to metadata.json
        try:
            with open(self.metadata_path, 'w') as f:
                json.dump(metadata, f, indent=4)
            
            print(f"{Fore.GREEN}Video metadata saved!{Style.RESET_ALL}")
            
            # Refresh parent dashboard
            self.parent.refresh_dashboard()
            
            # Close popup
            self.destroy()
        except Exception as e:
            print(f"{Fore.RED}Error saving metadata: {e}{Style.RESET_ALL}")


if __name__ == "__main__":
    app = YouTubeAutomationApp()
    app.mainloop()
