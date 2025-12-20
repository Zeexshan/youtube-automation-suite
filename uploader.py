import os
import time
import json
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from colorama import Fore, Style

class YouTubeUploader:
    def __init__(self):
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        print(f"{Fore.CYAN}Initializing Browser with Persistent Profile...{Style.RESET_ALL}")
        options = uc.ChromeOptions()
        options.add_argument("--start-maximized")
        
        # Save login session
        profile_path = os.path.join(os.getcwd(), "chrome_profile")
        options.add_argument(f"--user-data-dir={profile_path}")
        
        self.driver = uc.Chrome(options=options, use_subprocess=True)
        self.wait = WebDriverWait(self.driver, 30) # Increased wait to 30s
        
    def check_login(self):
        try:
            self.driver.get("https://studio.youtube.com")
            if "accounts.google.com" in self.driver.current_url:
                print(f"{Fore.YELLOW}--- FIRST TIME LOGIN REQUIRED ---{Style.RESET_ALL}")
                input(f"\n{Fore.GREEN}Log in to Google, then press ENTER here...{Style.RESET_ALL}")
            else:
                print(f"{Fore.GREEN}Login detected!{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}Error checking login: {e}{Style.RESET_ALL}")
            return False
            
    def force_click(self, element):
        """Javascript Click (Ignores obstructions)"""
        self.driver.execute_script("arguments[0].click();", element)
    
    def safe_click(self, element):
        """Executes a JavaScript click to bypass ALL overlays."""
        try:
            self.driver.execute_script("arguments[0].click();", element)
            time.sleep(0.5)
        except Exception as e:
            print(f"{Fore.YELLOW}JS Click failed: {e}{Style.RESET_ALL}")
    
    def handle_popups(self):
        """Aggressively closes any dialogs blocking the screen"""
        try:
            # 1. Close 'Video Processing' / 'Upload Complete' dialogs
            close_buttons = self.driver.find_elements(By.ID, "close-button")
            for btn in close_buttons:
                if btn.is_displayed():
                    self.force_click(btn)
                    print(f"{Fore.YELLOW}Closed a popup dialog.{Style.RESET_ALL}")
                    time.sleep(1)
            
            # 2. Close 'Welcome' or 'Dark Mode' tooltips
            dismiss_btns = self.driver.find_elements(By.XPATH, "//*[text()='Dismiss' or text()='Close']")
            for btn in dismiss_btns:
                if btn.is_displayed():
                    self.force_click(btn)
        except:
            pass

    def upload_video(self, video_path, metadata):
        try:
            print(f"{Fore.CYAN}Navigating to Dashboard...{Style.RESET_ALL}")
            if "studio.youtube.com" not in self.driver.current_url:
                self.driver.get("https://studio.youtube.com")
            time.sleep(3)
            
            # KILL POPUPS BEFORE STARTING
            self.handle_popups()
            
            # --- FIND CREATE BUTTON ---
            print(f"{Fore.CYAN}Looking for Create button...{Style.RESET_ALL}")
            create_button = None
            try:
                create_button = self.wait.until(EC.presence_of_element_located((By.ID, "create-icon")))
            except:
                try:
                    create_button = self.driver.find_element(By.XPATH, "//*[text()='Create']")
                except:
                    pass

            if create_button:
                self.force_click(create_button)
            else:
                print(f"{Fore.RED}Could not find Create button. Retrying navigation...{Style.RESET_ALL}")
                self.driver.get("https://studio.youtube.com")
                return False
            
            time.sleep(1)
            
            # Click "Upload videos"
            print(f"{Fore.CYAN}Clicking Upload Video...{Style.RESET_ALL}")
            upload_button = self.wait.until(EC.presence_of_element_located((By.ID, "text-item-0")))
            self.force_click(upload_button)
            time.sleep(2)
            
            # Send file
            print(f"{Fore.CYAN}Uploading file: {video_path}...{Style.RESET_ALL}")
            file_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
            abs_path = os.path.abspath(video_path)
            file_input.send_keys(abs_path)
            
            # --- CRITICAL FIX: WAIT FOR TITLE BOX ---
            # We wait longer here because the file is being processed
            print(f"{Fore.CYAN}Waiting for file processing (Title box)...{Style.RESET_ALL}")
            title_input = self.wait.until(EC.element_to_be_clickable((By.ID, "textbox")))
            time.sleep(1)
            
            # Fill title
            title_input.clear()
            title_input.send_keys(metadata.get("title", "Untitled"))
            print(f"{Fore.GREEN}Title set.{Style.RESET_ALL}")
            
            # === TASK 1: SET DESCRIPTION ===
            try:
                print(f"{Fore.CYAN}Setting description...{Style.RESET_ALL}")
                desc_box = self.wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@aria-label,'Description')]//div[@contenteditable='true']")))
                desc_box.clear()
                desc_box.send_keys(metadata.get('description', ''))
                print(f"{Fore.GREEN}Description set.{Style.RESET_ALL}")
            except:
                print(f"{Fore.YELLOW}Description field not found. Skipping.{Style.RESET_ALL}")
            
            # === TASK 1: SET TAGS ===
            try:
                print(f"{Fore.CYAN}Setting tags...{Style.RESET_ALL}")
                # Scroll down
                self.driver.execute_script("window.scrollTo(0, 500)")
                time.sleep(1)
                
                # Click Show more
                show_more_btn = self.driver.find_element(By.XPATH, "//button[@aria-label='Show more']")
                self.force_click(show_more_btn)
                time.sleep(1)
                
                # Find and fill tags input
                tags_input = self.wait.until(EC.presence_of_element_located((By.XPATH, "//input[@aria-label='Tags']")))
                tags_list = metadata.get('tags', [])
                if isinstance(tags_list, list):
                    tags_string = ", ".join(tags_list)
                else:
                    tags_string = str(tags_list)
                tags_input.send_keys(tags_string)
                print(f"{Fore.GREEN}Tags set.{Style.RESET_ALL}")
            except:
                print(f"{Fore.YELLOW}Tags field not found. Skipping.{Style.RESET_ALL}")
            
            # Kids Check (No)
            time.sleep(1)
            no_kids = self.wait.until(EC.presence_of_element_located((By.NAME, "VIDEO_MADE_FOR_KIDS_NOT_MFK")))
            self.force_click(no_kids)
            
            # Click Next x3
            for i in range(3):
                next_btn = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.ID, "next-button")))
                self.force_click(next_btn)
                time.sleep(1)
            
            # Visibility (Scroll to ensure visibility)
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(1)
            visibility = metadata.get("visibility", "private").lower()
            if visibility == "public":
                self.force_click(self.driver.find_element(By.NAME, "PUBLIC"))
            elif visibility == "unlisted":
                self.force_click(self.driver.find_element(By.NAME, "UNLISTED"))
            else:
                self.force_click(self.driver.find_element(By.NAME, "PRIVATE"))
            
            # PLAYLIST LOGIC
            playlist_name = metadata.get('playlist', '').strip()
            
            if not playlist_name or playlist_name == "(None)":
                print(f"{Fore.CYAN}[INFO] No playlist selected. Skipping.{Style.RESET_ALL}")
            else:
                try:
                    print(f"{Fore.CYAN}[INFO] Adding to playlist: {playlist_name}{Style.RESET_ALL}")
                    # 1. Click 'Playlists' Dropdown (Wait 10s)
                    playlist_btn = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Playlists']")))
                    self.safe_click(playlist_btn)
                    time.sleep(1)
                    
                    # 2. Find Checkbox by Text (Wait 10s)
                    checkbox = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, f"//span[contains(text(), '{playlist_name}')]/ancestor::ytcp-checkbox-lit")))
                    self.safe_click(checkbox)
                    time.sleep(1)
                    
                    # 3. Click Done
                    done_btn = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Done']")))
                    self.safe_click(done_btn)
                    
                except TimeoutException:
                    print(f"{Fore.YELLOW}[WARNING] Playlist '{playlist_name}' not found. Uploading without it.{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.YELLOW}[WARNING] Playlist error: {e}. Continuing.{Style.RESET_ALL}")
                finally:
                    time.sleep(1)  # Safety pause
                
            # Done
            print(f"{Fore.CYAN}Publishing...{Style.RESET_ALL}")
            self.force_click(self.driver.find_element(By.ID, "done-button"))
            
            # Wait for "Video Published" confirmation
            print(f"{Fore.GREEN}Waiting for upload to finish...{Style.RESET_ALL}")
            
            # Wait until the 'close' button appears, indicating success
            try:
                close_btn = self.wait.until(EC.presence_of_element_located((By.ID, "close-button")))
                print(f"{Fore.GREEN}Upload confirmed! Closing dialog.{Style.RESET_ALL}")
                self.force_click(close_btn)
                time.sleep(1)
            except:
                print(f"{Fore.YELLOW}Warning: Confirmation dialog didn't appear normally.{Style.RESET_ALL}")
                
            return True
            
        except Exception as e:
            print(f"{Fore.RED}Error uploading: {e}{Style.RESET_ALL}")
            # Refresh to clear any stuck state for the next video
            self.driver.refresh()
            time.sleep(5)
            return False

    def close(self):
        if self.driver:
            self.driver.quit()

def upload_all_videos():
    print(f"\n{Fore.YELLOW}--- Starting YouTube Upload ---{Style.RESET_ALL}")
    uploader = YouTubeUploader()
    uploader.setup_driver()
    
    if not uploader.check_login():
        uploader.close()
        return
    
    ready_dir = "ready_to_upload"
    for folder in os.listdir(ready_dir):
        folder_path = os.path.join(ready_dir, folder)
        if not os.path.isdir(folder_path): continue
        
        video_path = None
        for file in os.listdir(folder_path):
            if file.lower().endswith(".mp4"):
                video_path = os.path.join(folder_path, file)
                break
        
        if video_path:
            try:
                with open(os.path.join(folder_path, "metadata.json"), 'r') as f:
                    metadata = json.load(f)
                
                if metadata.get("status") == "uploaded":
                    print(f"Skipping already uploaded: {folder}")
                    continue

                if uploader.upload_video(video_path, metadata):
                    print(f"DONE: {folder}")
                    metadata["status"] = "uploaded"
                    with open(os.path.join(folder_path, "metadata.json"), 'w') as f:
                        json.dump(metadata, f, indent=4)
                else:
                    print(f"FAILED: {folder}")
            except Exception as e:
                print(f"Skipping {folder}: {e}")

if __name__ == "__main__":
    upload_all_videos()
