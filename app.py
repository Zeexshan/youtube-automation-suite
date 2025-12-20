import sys
import os
import threading
import json
import time
import subprocess
import shutil
from pathlib import Path
import customtkinter as ctk
from colorama import Fore, Style, init

from uploader import YouTubeUploader
from preprocessor import scan_and_process, OUTPUT_DIR, INPUT_DIR
from templates_manager import TemplateManager

init(autoreset=True)

# Apple Dark Theme Colors
COLORS = {
    'bg_dark': '#0D0D0D',
    'bg_sidebar': '#1C1C1E',
    'bg_card': '#2C2C2E',
    'bg_elevated': '#3A3A3C',
    'accent_blue': '#0A84FF',
    'accent_green': '#30D158',
    'accent_red': '#FF453A',
    'text_primary': '#FFFFFF',
    'text_secondary': '#98989D',
    'border': '#38383A'
}


class TextRedirector(object):
    """Redirects stdout/stderr to a CTk TextBox"""
    def __init__(self, text_widget):
        self.text_widget = text_widget
        
    def write(self, string):
        if string.strip():
            self.text_widget.insert(ctk.END, string)
            self.text_widget.see(ctk.END)
            self.text_widget.update()
    
    def flush(self):
        pass


class YouTubeAutomationApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("YouTube Command Center")
        self.geometry("1200x850")
        self.resizable(True, True)
        ctk.set_appearance_mode("Dark")
        
        self.uploader = None
        self.template_manager = TemplateManager()
        
        self.configure(fg_color=COLORS['bg_dark'])
        
        self.setup_ui()
        self.redirect_output()
    
    def redirect_output(self):
        """Redirect print statements to log textbox"""
        sys.stdout = TextRedirector(self.log_textbox)
        sys.stderr = TextRedirector(self.log_textbox)
    
    def setup_ui(self):
        """Build the Apple Dark aesthetic UI with grid layout"""
        # Main grid layout
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)  # Sidebar (fixed width)
        self.grid_columnconfigure(1, weight=1)  # Main content (expandable)
        
        # === SIDEBAR (Column 0) ===
        sidebar = ctk.CTkFrame(self, fg_color=COLORS['bg_sidebar'], width=280)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        sidebar.grid_propagate(False)
        
        # Sidebar Header
        header = ctk.CTkLabel(
            sidebar,
            text="🎬 Command Center",
            font=("Segoe UI", 20, "bold"),
            text_color=COLORS['text_primary']
        )
        header.pack(pady=(25, 30), padx=15)
        
        # Nav Buttons
        self.open_folder_btn = ctk.CTkButton(
            sidebar,
            text="📁 Open Folder",
            command=self.on_open_input_folder,
            fg_color=COLORS['bg_elevated'],
            hover_color=COLORS['accent_blue'],
            text_color=COLORS['text_primary'],
            height=44,
            corner_radius=10,
            anchor="w",
            font=("Helvetica", 12, "bold")
        )
        self.open_folder_btn.pack(fill=ctk.X, padx=15, pady=(0, 10))
        
        self.import_btn = ctk.CTkButton(
            sidebar,
            text="⚡ Import Videos",
            command=self.on_process_click,
            fg_color=COLORS['bg_elevated'],
            hover_color=COLORS['accent_green'],
            text_color=COLORS['text_primary'],
            height=44,
            corner_radius=10,
            anchor="w",
            font=("Helvetica", 12, "bold")
        )
        self.import_btn.pack(fill=ctk.X, padx=15, pady=(0, 10))
        
        self.login_btn = ctk.CTkButton(
            sidebar,
            text="🔐 Login Profile",
            command=self.on_login_click,
            fg_color=COLORS['bg_elevated'],
            hover_color=COLORS['accent_blue'],
            text_color=COLORS['text_primary'],
            height=44,
            corner_radius=10,
            anchor="w",
            font=("Helvetica", 12, "bold")
        )
        self.login_btn.pack(fill=ctk.X, padx=15, pady=(0, 20))
        
        # Sidebar Footer Spacer
        spacer = ctk.CTkFrame(sidebar, fg_color="transparent")
        spacer.pack(fill=ctk.BOTH, expand=True)
        
        # Upload Button (Pinned to bottom)
        upload_btn = ctk.CTkButton(
            sidebar,
            text="🚀 START UPLOAD",
            command=self.on_upload_click,
            fg_color=COLORS['accent_blue'],
            hover_color="#0066CC",
            text_color=COLORS['text_primary'],
            height=50,
            corner_radius=10,
            font=("Helvetica", 13, "bold")
        )
        upload_btn.pack(fill=ctk.X, padx=15, pady=(0, 15))
        
        # === MAIN AREA (Column 1) ===
        main_frame = ctk.CTkFrame(self, fg_color=COLORS['bg_dark'])
        main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        main_frame.grid_rowconfigure(0, weight=0)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_rowconfigure(2, weight=0)
        main_frame.grid_rowconfigure(3, weight=0)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Title section
        title_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Ready to Upload",
            font=("Helvetica", 18, "bold"),
            text_color=COLORS['text_primary']
        )
        title_label.pack(side=ctk.LEFT, anchor="w")
        
        # Scrollable videos container
        self.videos_container = ctk.CTkScrollableFrame(
            main_frame,
            fg_color=COLORS['bg_dark'],
            scrollbar_button_color=COLORS['bg_elevated'],
            scrollbar_button_hover_color=COLORS['accent_blue']
        )
        self.videos_container.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        
        # Log label
        log_label = ctk.CTkLabel(
            main_frame,
            text="Activity Log",
            font=("Helvetica", 12, "bold"),
            text_color=COLORS['text_primary']
        )
        log_label.grid(row=2, column=0, sticky="ew", pady=(10, 5))
        
        # Log textbox
        self.log_textbox = ctk.CTkTextbox(
            main_frame,
            height=80,
            fg_color=COLORS['bg_card'],
            text_color=COLORS['accent_green'],
            border_color=COLORS['border'],
            border_width=1,
            font=("Courier", 9)
        )
        self.log_textbox.grid(row=3, column=0, sticky="nsew")
        self.log_textbox.configure(state=ctk.NORMAL)
        main_frame.grid_rowconfigure(3, weight=0)
        
        self.refresh_dashboard()
    
    def create_card(self, parent, folder_path, folder_name, title, status):
        """Create a video card with Apple aesthetic"""
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS['bg_card'],
            corner_radius=16,
            border_width=1,
            border_color=COLORS['border']
        )
        card.pack(fill=ctk.X, pady=8)
        
        # Content frame
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill=ctk.BOTH, expand=True, padx=16, pady=12)
        content.grid_columnconfigure(0, weight=1)
        
        # Title and Status row
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        header.grid_columnconfigure(0, weight=1)
        
        title_label = ctk.CTkLabel(
            header,
            text=title[:50] + ("..." if len(title) > 50 else ""),
            font=("Helvetica", 12, "bold"),
            text_color=COLORS['text_primary']
        )
        title_label.grid(row=0, column=0, sticky="w")
        
        # Status badge
        status_color = COLORS['accent_green'] if status == "Uploaded" else COLORS['text_secondary']
        status_label = ctk.CTkLabel(
            header,
            text=f"● {status}",
            font=("Helvetica", 10),
            text_color=status_color
        )
        status_label.grid(row=0, column=1, sticky="e", padx=(10, 0))
        
        # Details row
        details = ctk.CTkFrame(content, fg_color="transparent")
        details.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        details.grid_columnconfigure(0, weight=1)
        
        folder_label = ctk.CTkLabel(
            details,
            text=f"ID: {folder_name[:16]}...",
            font=("Helvetica", 9),
            text_color=COLORS['text_secondary']
        )
        folder_label.grid(row=0, column=0, sticky="w")
        
        # Buttons
        button_frame = ctk.CTkFrame(content, fg_color="transparent")
        button_frame.grid(row=2, column=0, sticky="ew")
        button_frame.grid_columnconfigure(0, weight=1)
        
        edit_btn = ctk.CTkButton(
            button_frame,
            text="✏️ Edit",
            command=lambda: self.open_editor(folder_path, folder_name),
            fg_color=COLORS['accent_blue'],
            hover_color="#0066CC",
            text_color=COLORS['text_primary'],
            height=32,
            corner_radius=8,
            width=60,
            font=("Helvetica", 10, "bold")
        )
        edit_btn.pack(side=ctk.LEFT, padx=(0, 8))
        
        delete_btn = ctk.CTkButton(
            button_frame,
            text="❌ Delete",
            command=lambda: self.delete_video(folder_path),
            fg_color=COLORS['accent_red'],
            hover_color="#CC3A2F",
            text_color=COLORS['text_primary'],
            height=32,
            corner_radius=8,
            width=60,
            font=("Helvetica", 10, "bold")
        )
        delete_btn.pack(side=ctk.LEFT)
    
    def refresh_dashboard(self):
        """Refresh video dashboard"""
        for widget in self.videos_container.winfo_children():
            widget.destroy()
        
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        video_folders = [f for f in os.listdir(OUTPUT_DIR) if os.path.isdir(os.path.join(OUTPUT_DIR, f))]
        
        if not video_folders:
            empty = ctk.CTkLabel(
                self.videos_container,
                text="No videos ready. Import videos to get started.",
                text_color=COLORS['text_secondary'],
                font=("Helvetica", 11)
            )
            empty.pack(pady=40)
            return
        
        for folder in sorted(video_folders):
            folder_path = os.path.join(OUTPUT_DIR, folder)
            metadata_path = os.path.join(folder_path, "metadata.json")
            
            title = folder
            status = "Pending"
            
            if os.path.exists(metadata_path):
                try:
                    with open(metadata_path, 'r') as f:
                        metadata = json.load(f)
                        title = metadata.get("title", folder)
                        status = metadata.get("status", "Pending")
                except:
                    pass
            
            self.create_card(self.videos_container, folder_path, folder, title, status)
    
    def on_open_input_folder(self):
        """Open input_videos directory"""
        try:
            os.makedirs(INPUT_DIR, exist_ok=True)
            
            if sys.platform == "win32":
                os.startfile(os.path.abspath(INPUT_DIR))
            elif sys.platform == "darwin":
                subprocess.call(['open', os.path.abspath(INPUT_DIR)])
            else:
                subprocess.call(['xdg-open', os.path.abspath(INPUT_DIR)])
            
            print(f"{Fore.GREEN}Opened input folder{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
    
    def on_login_click(self):
        """Handle login"""
        thread = threading.Thread(target=self.perform_login, daemon=True)
        thread.start()
    
    def perform_login(self):
        """Perform login"""
        try:
            print(f"{Fore.CYAN}Initializing YouTube Uploader...{Style.RESET_ALL}")
            self.uploader = YouTubeUploader()
            self.uploader.setup_driver()
            print(f"{Fore.CYAN}Checking login status...{Style.RESET_ALL}")
            self.uploader.check_login()
            print(f"{Fore.GREEN}Login saved!{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Login error: {e}{Style.RESET_ALL}")
    
    def on_process_click(self):
        """Handle import videos"""
        thread = threading.Thread(target=self.perform_processing, daemon=True)
        thread.start()
    
    def perform_processing(self):
        """Process videos"""
        try:
            print(f"{Fore.CYAN}Starting import...{Style.RESET_ALL}")
            os.makedirs(INPUT_DIR, exist_ok=True)
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            scan_and_process()
            print(f"{Fore.GREEN}Import complete!{Style.RESET_ALL}")
            self.refresh_dashboard()
        except Exception as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
    
    def delete_video(self, folder_path):
        """Delete video folder"""
        try:
            shutil.rmtree(folder_path)
            print(f"{Fore.GREEN}Video deleted{Style.RESET_ALL}")
            self.refresh_dashboard()
        except Exception as e:
            print(f"{Fore.RED}Delete error: {e}{Style.RESET_ALL}")
    
    def open_editor(self, folder_path, folder_name):
        """Open editor popup"""
        EditorPopup(self, folder_path, folder_name, self.template_manager)
    
    def on_upload_click(self):
        """Handle upload"""
        thread = threading.Thread(target=self.perform_upload, daemon=True)
        thread.start()
    
    def perform_upload(self):
        """Perform upload"""
        try:
            print(f"{Fore.CYAN}Starting upload...{Style.RESET_ALL}")
            
            if self.uploader is None:
                print(f"{Fore.CYAN}Initializing uploader...{Style.RESET_ALL}")
                self.uploader = YouTubeUploader()
                self.uploader.setup_driver()
                if not self.uploader.check_login():
                    print(f"{Fore.RED}Login failed{Style.RESET_ALL}")
                    return
            
            if not os.path.exists(OUTPUT_DIR):
                print(f"{Fore.YELLOW}No videos found{Style.RESET_ALL}")
                return
            
            # === TASK 3: CREATE UPLOADED_VIDEOS FOLDER ===
            uploaded_dir = "uploaded_videos"
            os.makedirs(uploaded_dir, exist_ok=True)
            
            folders = [f for f in os.listdir(OUTPUT_DIR) if os.path.isdir(os.path.join(OUTPUT_DIR, f))]
            
            if not folders:
                print(f"{Fore.YELLOW}No videos to upload{Style.RESET_ALL}")
                return
            
            print(f"{Fore.CYAN}Found {len(folders)} videos{Style.RESET_ALL}")
            
            for idx, folder in enumerate(folders, 1):
                print(f"\n{Fore.YELLOW}Uploading {idx}/{len(folders)}...{Style.RESET_ALL}")
                
                folder_path = os.path.join(OUTPUT_DIR, folder)
                video_file = None
                metadata = {}
                
                for file in os.listdir(folder_path):
                    if file.endswith(".mp4"):
                        video_file = os.path.join(folder_path, file)
                    elif file == "metadata.json":
                        with open(os.path.join(folder_path, file), 'r') as f:
                            metadata = json.load(f)
                
                if video_file and metadata:
                    if self.uploader.upload_video(video_file, metadata):
                        print(f"{Fore.GREEN}Upload successful!{Style.RESET_ALL}")
                        # === TASK 3: MOVE TO UPLOADED_VIDEOS ===
                        try:
                            dest_path = os.path.join(uploaded_dir, folder)
                            shutil.move(folder_path, dest_path)
                            print(f"{Fore.GREEN}Moved to uploaded folder.{Style.RESET_ALL}")
                        except Exception as e:
                            print(f"{Fore.YELLOW}Warning: Could not move folder: {e}{Style.RESET_ALL}")
                        self.refresh_dashboard()
                    else:
                        print(f"{Fore.RED}Upload failed{Style.RESET_ALL}")
                    time.sleep(2)
            
            print(f"\n{Fore.GREEN}All uploads complete!{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Upload error: {e}{Style.RESET_ALL}")


class EditorPopup(ctk.CTkToplevel):
    """Video metadata editor popup"""
    
    def __init__(self, parent, folder_path, folder_name, template_manager):
        super().__init__(parent)
        
        self.title("Edit Video")
        self.geometry("500x700")
        self.configure(fg_color=COLORS['bg_dark'])
        
        self.folder_path = folder_path
        self.folder_name = folder_name
        self.template_manager = template_manager
        self.parent = parent
        
        self.metadata_path = os.path.join(folder_path, "metadata.json")
        self.metadata = self.load_metadata()
        
        self.setup_ui()
    
    def load_metadata(self):
        """Load metadata from file"""
        try:
            if os.path.exists(self.metadata_path):
                with open(self.metadata_path, 'r') as f:
                    return json.load(f)
        except:
            pass
        
        return {
            "title": self.folder_name,
            "description": "",
            "tags": [],
            "visibility": "private",
            "playlist": ""
        }
    
    def setup_ui(self):
        """Build editor UI"""
        container = ctk.CTkScrollableFrame(self, fg_color=COLORS['bg_dark'])
        container.pack(fill=ctk.BOTH, expand=True, padx=15, pady=15)
        
        # Title
        ctk.CTkLabel(container, text="Title:", font=("Helvetica", 11, "bold"), text_color=COLORS['text_primary']).pack(anchor="w", pady=(0, 5))
        self.title_entry = ctk.CTkEntry(container, fg_color=COLORS['bg_card'], border_color=COLORS['border'])
        self.title_entry.pack(fill=ctk.X, pady=(0, 10))
        self.title_entry.insert(0, self.metadata.get("title", ""))
        
        # Description
        ctk.CTkLabel(container, text="Description:", font=("Helvetica", 11, "bold"), text_color=COLORS['text_primary']).pack(anchor="w", pady=(0, 5))
        self.desc_textbox = ctk.CTkTextbox(container, height=80, fg_color=COLORS['bg_card'], border_color=COLORS['border'])
        self.desc_textbox.pack(fill=ctk.X, pady=(0, 10))
        self.desc_textbox.insert(ctk.END, self.metadata.get("description", ""))
        
        # Tags
        ctk.CTkLabel(container, text="Tags (comma-separated):", font=("Helvetica", 11, "bold"), text_color=COLORS['text_primary']).pack(anchor="w", pady=(0, 5))
        self.tags_entry = ctk.CTkEntry(container, fg_color=COLORS['bg_card'], border_color=COLORS['border'])
        self.tags_entry.pack(fill=ctk.X, pady=(0, 10))
        self.tags_entry.insert(0, ", ".join(self.metadata.get("tags", [])))
        
        # Visibility
        ctk.CTkLabel(container, text="Visibility:", font=("Helvetica", 11, "bold"), text_color=COLORS['text_primary']).pack(anchor="w", pady=(0, 5))
        self.visibility_dropdown = ctk.CTkComboBox(container, values=["Private", "Public", "Unlisted"], fg_color=COLORS['bg_card'], border_color=COLORS['border'])
        self.visibility_dropdown.pack(fill=ctk.X, pady=(0, 10))
        self.visibility_dropdown.set(self.metadata.get("visibility", "Private").capitalize())
        
        # Playlist
        ctk.CTkLabel(container, text="Playlist:", font=("Helvetica", 11, "bold"), text_color=COLORS['text_primary']).pack(anchor="w", pady=(0, 5))
        playlist_options = ["(None)"]
        self.playlist_dropdown = ctk.CTkComboBox(container, values=playlist_options, fg_color=COLORS['bg_card'], border_color=COLORS['border'])
        self.playlist_dropdown.pack(fill=ctk.X, pady=(0, 10))
        self.playlist_dropdown.set(self.metadata.get("playlist", "") or "(None)")
        
        # Template dropdown
        ctk.CTkLabel(container, text="Load Template:", font=("Helvetica", 11, "bold"), text_color=COLORS['text_primary']).pack(anchor="w", pady=(0, 5))
        template_names = self.template_manager.get_template_names()
        self.template_dropdown = ctk.CTkComboBox(container, values=template_names if template_names else ["No templates"], command=self.on_template_select, fg_color=COLORS['bg_card'], border_color=COLORS['border'])
        self.template_dropdown.pack(fill=ctk.X, pady=(0, 15))
        
        # Buttons
        button_frame = ctk.CTkFrame(container, fg_color="transparent")
        button_frame.pack(fill=ctk.X, pady=(10, 0))
        
        save_template_btn = ctk.CTkButton(button_frame, text="💾 Save as Template", command=self.save_as_template, fg_color=COLORS['bg_elevated'], height=35, font=("Helvetica", 10))
        save_template_btn.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True, padx=(0, 5))
        
        save_video_btn = ctk.CTkButton(button_frame, text="✓ Save Video", command=self.save_video, fg_color=COLORS['accent_green'], height=35, font=("Helvetica", 10))
        save_video_btn.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True)
    
    def on_template_select(self, selection):
        """Load template values"""
        if selection == "No templates":
            return
        
        template = self.template_manager.get_template(selection)
        if template:
            self.desc_textbox.delete("1.0", ctk.END)
            self.desc_textbox.insert(ctk.END, template.get("description", ""))
            self.tags_entry.delete(0, ctk.END)
            self.tags_entry.insert(0, ", ".join(template.get("tags", [])))
            self.visibility_dropdown.set(template.get("visibility", "Private").capitalize())
            self.playlist_dropdown.set(template.get("playlist", "") or "(None)")
    
    def save_as_template(self):
        """Save as template"""
        dialog = ctk.CTkInputDialog(text="Enter template name:", title="Save as Template")
        template_name = dialog.get_input()
        
        if not template_name:
            return
        
        template_data = {
            "description": self.desc_textbox.get("1.0", ctk.END).strip(),
            "tags": [t.strip() for t in self.tags_entry.get().split(",") if t.strip()],
            "visibility": self.visibility_dropdown.get().lower(),
            "playlist": self.playlist_dropdown.get() if self.playlist_dropdown.get() != "(None)" else ""
        }
        
        if self.template_manager.save_template(template_name, template_data):
            print(f"{Fore.GREEN}Template saved!{Style.RESET_ALL}")
    
    def save_video(self):
        """Save video metadata"""
        metadata = {
            "title": self.title_entry.get(),
            "description": self.desc_textbox.get("1.0", ctk.END).strip(),
            "tags": [t.strip() for t in self.tags_entry.get().split(",") if t.strip()],
            "visibility": self.visibility_dropdown.get().lower(),
            "playlist": self.playlist_dropdown.get() if self.playlist_dropdown.get() != "(None)" else "",
            "schedule_date": self.metadata.get("schedule_date", ""),
            "schedule_time": self.metadata.get("schedule_time", ""),
            "made_for_kids": self.metadata.get("made_for_kids", False),
            "status": self.metadata.get("status", "Pending")
        }
        
        try:
            with open(self.metadata_path, 'w') as f:
                json.dump(metadata, f, indent=4)
            
            print(f"{Fore.GREEN}Video saved!{Style.RESET_ALL}")
            self.parent.refresh_dashboard()
            self.destroy()
        except Exception as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")


if __name__ == "__main__":
    app = YouTubeAutomationApp()
    app.mainloop()
