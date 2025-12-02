"""
Selenium service for browser automation
"""

import json
import time
from typing import Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException


class SeleniumService:
    """Selenium browser automation service"""
    
    def __init__(self, cookies: Dict[str, str], localstorage: Dict[str, any],
                 headless: bool = True, timeout: int = 10):
        self.cookies = cookies
        self.localstorage = localstorage
        self.headless = headless
        self.timeout = timeout
        self.driver = None
        self.wait = None
        
    def setup_driver(self, user_agent: str, window_size: str):
        """Setup Chrome driver"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument(f'--window-size={window_size}')
        chrome_options.add_argument(f'user-agent={user_agent}')
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, self.timeout)
        
        print("✅ Chrome driver initialized")
        return self.driver
    
    def inject_auth(self, base_url: str):
        """Inject cookies and localStorage"""
        if not self.driver:
            raise Exception("Driver not initialized")
        
        # Navigate to domain first
        print(f"🌐 Navigating to {base_url}...")
        self.driver.get(base_url)
        time.sleep(2)
        
        # Add cookies
        print("🍪 Injecting cookies...")
        for name, value in self.cookies.items():
            try:
                self.driver.add_cookie({
                    'name': name,
                    'value': value,
                    'domain': '.diagvctech.com'
                })
                print(f"  ✅ Cookie: {name}")
            except Exception as e:
                print(f"  ⚠️  Failed to add cookie {name}: {e}")
        
        # Inject localStorage
        print("💾 Injecting localStorage...")
        for key, value in self.localstorage.items():
            if isinstance(value, (dict, list)):
                value_str = json.dumps(value).replace('"', '\\"').replace("'", "\\'")
            else:
                value_str = str(value).replace('"', '\\"').replace("'", "\\'")
            
            script = f'window.localStorage.setItem("{key}", "{value_str}");'
            try:
                self.driver.execute_script(script)
                print(f"  ✅ LocalStorage: {key}")
            except Exception as e:
                print(f"  ⚠️  Failed to set localStorage {key}: {e}")
        
        # Verify localStorage
        print("\n🔍 Verifying localStorage...")
        for key in self.localstorage.keys():
            try:
                stored_value = self.driver.execute_script(f'return window.localStorage.getItem("{key}");')
                if stored_value:
                    print(f"  ✅ {key}: {stored_value[:50]}...")
                else:
                    print(f"  ❌ {key}: NOT FOUND")
            except Exception as e:
                print(f"  ⚠️  Error checking {key}: {e}")
        
        print("\n✅ Authentication injected successfully")
    
    def fetch_json(self, url: str) -> Optional[Dict]:
        """Fetch JSON data from URL"""
        try:
            print(f"📡 Fetching: {url}")
            self.driver.get(url)
            time.sleep(1)
            
            # Try to extract JSON from page
            try:
                # Try <pre> tag first
                pre_element = self.driver.find_element(By.TAG_NAME, "pre")
                json_text = pre_element.text
            except NoSuchElementException:
                # Try body
                body_element = self.driver.find_element(By.TAG_NAME, "body")
                json_text = body_element.text
            
            # Parse JSON
            data = json.loads(json_text)
            print(f"  ✅ Success")
            return data
            
        except json.JSONDecodeError as e:
            print(f"  ❌ JSON parse error: {e}")
            print(f"  Content: {json_text[:200] if 'json_text' in locals() else 'N/A'}")
            return None
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return None
    
    def close(self):
        """Close browser"""
        if self.driver:
            self.driver.quit()
            print("✅ Browser closed")
