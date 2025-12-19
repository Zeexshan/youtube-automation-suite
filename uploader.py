import os
import pickle
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from colorama import Fore, Style

class YouTubeUploader:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.cookies_file = "cookies.pkl"
        
    def setup_driver(self):
        """Initialize Selenium WebDriver with headless options"""
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-software-rasterizer")
        
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 15)
        
    def load_cookies(self):
        """Load authentication cookies from file"""
        if not os.path.exists(self.cookies_file):
            print(f"{Fore.RED}Error: No authentication cookies found!{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Manual login required locally first.{Style.RESET_ALL}")
            print(f"Please run this tool locally with a non-headless browser to authenticate once.")
            return False
        
        try:
            self.driver.get("https://www.youtube.com")
            with open(self.cookies_file, "rb") as f:
                cookies = pickle.load(f)
                for cookie in cookies:
                    try:
                        self.driver.add_cookie(cookie)
                    except:
                        pass
            self.driver.refresh()
            time.sleep(2)
            return True
        except Exception as e:
            print(f"{Fore.RED}Error loading cookies: {e}{Style.RESET_ALL}")
            return False
    
    def upload_video(self, video_path, metadata):
        """Upload a video to YouTube"""
        try:
            # Navigate to YouTube Studio
            print(f"{Fore.CYAN}Opening YouTube Studio...{Style.RESET_ALL}")
            self.driver.get("https://studio.youtube.com")
            time.sleep(3)
            
            # Click "Create" button
            create_button = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//yt-button-shape[@aria-label='Create a new video or post']"))
            )
            create_button.click()
            time.sleep(1)
            
            # Click "Upload videos"
            upload_button = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//yt-formatted-string[text()='Upload video']"))
            )
            upload_button.click()
            time.sleep(2)
            
            # Send file to input element
            print(f"{Fore.CYAN}Uploading file: {video_path}...{Style.RESET_ALL}")
            file_input = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
            )
            file_input.send_keys(os.path.abspath(video_path))
            time.sleep(5)
            
            # Fill title
            title_input = self.wait.until(
                EC.presence_of_element_located((By.ID, "textbox"))
            )
            title_input.clear()
            title_input.send_keys(metadata.get("title", "Untitled"))
            print(f"{Fore.GREEN}Title set: {metadata.get('title', 'Untitled')}{Style.RESET_ALL}")
            
            # Fill description
            description_input = self.driver.find_elements(By.ID, "textbox")[1]
            description_input.clear()
            description_input.send_keys(metadata.get("description", ""))
            print(f"{Fore.GREEN}Description set{Style.RESET_ALL}")
            
            # Handle "Made for kids" - Click "No"
            time.sleep(1)
            no_kids_button = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//yt-formatted-string[text()='No, it\\'s not made for kids']"))
            )
            no_kids_button.click()
            print(f"{Fore.GREEN}Set: Not made for kids{Style.RESET_ALL}")
            
            # Handle visibility
            visibility = metadata.get("visibility", "private").lower()
            visibility_button = self.wait.until(
                EC.element_to_be_clickable((By.NAME, "VIDEO_MADE_FOR_KIDS_MDE"))
            )
            visibility_button.click()
            time.sleep(1)
            
            if visibility == "public":
                public_option = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//yt-formatted-string[text()='Public']"))
                )
                public_option.click()
                print(f"{Fore.GREEN}Visibility: Public{Style.RESET_ALL}")
            elif visibility == "schedule":
                schedule_option = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//yt-formatted-string[text()='Schedule']"))
                )
                schedule_option.click()
                print(f"{Fore.GREEN}Visibility: Scheduled{Style.RESET_ALL}")
            else:
                private_option = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//yt-formatted-string[text()='Private']"))
                )
                private_option.click()
                print(f"{Fore.GREEN}Visibility: Private{Style.RESET_ALL}")
            
            # Click Next/Publish
            publish_button = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//yt-button-shape[@aria-label='Publish']"))
            )
            publish_button.click()
            print(f"{Fore.GREEN}Video published!{Style.RESET_ALL}")
            time.sleep(3)
            
            return True
            
        except Exception as e:
            print(f"{Fore.RED}Error uploading video: {e}{Style.RESET_ALL}")
            return False
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()

def upload_all_videos():
    """Scan ready_to_upload and upload all videos"""
    print(f"\n{Fore.YELLOW}--- Starting YouTube Upload ---{Style.RESET_ALL}")
    
    uploader = YouTubeUploader()
    uploader.setup_driver()
    
    if not uploader.load_cookies():
        uploader.close()
        return
    
    ready_dir = "ready_to_upload"
    if not os.path.exists(ready_dir):
        print(f"{Fore.YELLOW}No ready_to_upload directory found.{Style.RESET_ALL}")
        uploader.close()
        return
    
    uploaded = 0
    failed = 0
    
    for folder in os.listdir(ready_dir):
        folder_path = os.path.join(ready_dir, folder)
        if not os.path.isdir(folder_path):
            continue
        
        metadata_path = os.path.join(folder_path, "metadata.json")
        video_path = None
        
        # Find video file
        for file in os.listdir(folder_path):
            if file.lower().endswith(".mp4"):
                video_path = os.path.join(folder_path, file)
                break
        
        if not video_path or not os.path.exists(metadata_path):
            print(f"{Fore.YELLOW}Skipping {folder}: Missing video or metadata{Style.RESET_ALL}")
            continue
        
        # Load metadata
        try:
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
        except Exception as e:
            print(f"{Fore.RED}Error reading metadata for {folder}: {e}{Style.RESET_ALL}")
            failed += 1
            continue
        
        # Upload
        if uploader.upload_video(video_path, metadata):
            uploaded += 1
            print(f"{Fore.GREEN}Successfully uploaded {folder}{Style.RESET_ALL}\n")
        else:
            failed += 1
            print(f"{Fore.RED}Failed to upload {folder}{Style.RESET_ALL}\n")
    
    uploader.close()
    
    print(f"\n{Fore.YELLOW}--- Upload Summary ---{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Uploaded: {uploaded}{Style.RESET_ALL}")
    print(f"{Fore.RED}Failed: {failed}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}--- Finished ---{Style.RESET_ALL}\n")

if __name__ == "__main__":
    upload_all_videos()
