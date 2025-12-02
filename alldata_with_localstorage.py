#!/usr/bin/env python3
"""
AllData Vehicle Page Scraper with LocalStorage injection
Thêm localStorage và cookies để bypass authentication
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import json

def setup_driver():
    """Cấu hình Chrome driver"""
    chrome_options = Options()
    
    # Uncomment để chạy headless
    # chrome_options.add_argument('--headless')
    
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def inject_localstorage(driver, storage_data):
    """
    Inject localStorage vào browser
    
    Args:
        driver: Selenium WebDriver
        storage_data: Dict chứa key-value cho localStorage
    """
    print("\n🔧 Đang inject localStorage...")
    
    for key, value in storage_data.items():
        # Nếu value là dict/list, convert sang JSON string
        if isinstance(value, (dict, list)):
            value_str = json.dumps(value)
        else:
            value_str = str(value)
        
        # Escape quotes để tránh lỗi JavaScript
        value_str = value_str.replace('"', '\\"')
        
        # Inject vào localStorage
        script = f'window.localStorage.setItem("{key}", "{value_str}");'
        driver.execute_script(script)
        print(f"  ✅ Set localStorage['{key}']")
    
    # Verify
    print("\n🔍 Verifying localStorage...")
    for key in storage_data.keys():
        stored_value = driver.execute_script(f'return window.localStorage.getItem("{key}");')
        if stored_value:
            print(f"  ✅ localStorage['{key}'] = {stored_value[:100]}...")
        else:
            print(f"  ❌ localStorage['{key}'] = null")

def add_cookies(driver, cookies_dict):
    """Thêm cookies vào browser"""
    print("\n🍪 Đang thêm cookies...")
    
    for name, value in cookies_dict.items():
        try:
            driver.add_cookie({
                'name': name,
                'value': value,
                'domain': '.diagvctech.com'
            })
            print(f"  ✅ Added cookie: {name}")
        except Exception as e:
            print(f"  ⚠️  Failed to add cookie {name}: {e}")

def scrape_with_localstorage(url, cookies=None, localstorage=None):
    """
    Truy cập trang với cookies và localStorage
    """
    driver = setup_driver()
    
    try:
        # Bước 1: Truy cập domain trước để set cookies và localStorage
        print("🌐 Bước 1: Truy cập domain để setup...")
        driver.get("https://my-alldata.diagvctech.com")
        time.sleep(2)
        
        # Bước 2: Thêm cookies
        if cookies:
            add_cookies(driver, cookies)
        
        # Bước 3: Inject localStorage
        if localstorage:
            inject_localstorage(driver, localstorage)
        
        # Bước 4: Truy cập trang target
        print(f"\n🌐 Bước 2: Truy cập target URL...")
        print(f"URL: {url}")
        driver.get(url)
        
        # Đợi trang load
        print("\n⏳ Đợi trang load...")
        time.sleep(5)
        
        # Lấy thông tin
        page_title = driver.title
        current_url = driver.current_url
        
        print(f"\n📄 Page Title: {page_title}")
        print(f"🔗 Current URL: {current_url}")
        
        # Chụp screenshot
        screenshot_path = "/home/huyhk/huyhkGit/diagvctech/alldata_with_localstorage.png"
        driver.save_screenshot(screenshot_path)
        print(f"📸 Screenshot: {screenshot_path}")
        
        # Lưu HTML
        html_path = "/home/huyhk/huyhkGit/diagvctech/alldata_with_localstorage.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        print(f"💾 HTML: {html_path}")
        
        # Phân tích trang
        print("\n🔍 Phân tích trang...")
        
        # Kiểm tra xem có bị redirect không
        if current_url != url:
            print(f"⚠️  Trang bị redirect từ {url} → {current_url}")
        else:
            print(f"✅ Trang không bị redirect")
        
        # Tìm headings
        try:
            headings = driver.find_elements(By.CSS_SELECTOR, "h1, h2, h3, h4")
            if headings:
                print(f"\n📋 Tìm thấy {len(headings)} headings:")
                for h in headings[:10]:
                    if h.text:
                        print(f"  • {h.tag_name}: {h.text[:100]}")
        except Exception as e:
            print(f"❌ Lỗi khi tìm headings: {e}")
        
        # Tìm error messages
        try:
            error_selectors = [
                ".error", ".msg", "[class*='error']", 
                ".rs-modal-body", "[role='alertdialog']"
            ]
            for selector in error_selectors:
                errors = driver.find_elements(By.CSS_SELECTOR, selector)
                if errors:
                    print(f"\n⚠️  Tìm thấy elements với selector '{selector}':")
                    for err in errors[:3]:
                        if err.text:
                            print(f"  • {err.text[:200]}")
        except Exception as e:
            print(f"❌ Lỗi khi tìm error messages: {e}")
        
        # Lấy body text
        try:
            body = driver.find_element(By.TAG_NAME, "body")
            body_text = body.text
            
            text_path = "/home/huyhk/huyhkGit/diagvctech/alldata_with_localstorage.txt"
            with open(text_path, 'w', encoding='utf-8') as f:
                f.write(body_text)
            print(f"\n💾 Body text: {text_path}")
            
            # Preview
            if body_text:
                print(f"\n📝 Body text preview (first 500 chars):")
                print(body_text[:500])
        except Exception as e:
            print(f"❌ Lỗi khi lấy body text: {e}")
        
        # Đợi để xem trang
        print("\n⏳ Đợi 15 giây để xem trang...")
        time.sleep(15)
        
        return {
            'title': page_title,
            'url': current_url,
            'screenshot': screenshot_path,
            'html': html_path,
            'success': current_url == url
        }
        
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()
        
        # Screenshot lỗi
        try:
            error_screenshot = "/home/huyhk/huyhkGit/diagvctech/alldata_error_localstorage.png"
            driver.save_screenshot(error_screenshot)
            print(f"📸 Error screenshot: {error_screenshot}")
        except:
            pass
        raise
    
    finally:
        print("\n🔚 Đóng browser...")
        driver.quit()

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 ALLDATA SCRAPER WITH LOCALSTORAGE INJECTION")
    print("=" * 80)
    
    # URL target
    target_url = "https://my-alldata.diagvctech.com/migrate/repair/#/vehicle/65556"
    
    # Cookies
    cookies = {
        'dr-token': 'lSOEAfxnvyT4QxP5QwWf0VJvVezH7b0G4HYvW9Ik',
        'device-access': 'hV6YFJwNqXZA3lixsI4nwG05QiTW5Dvc',
        'fhost_session': 'eyJpdiI6Imtpb0tBYlUvK3YxVEpPWENmc1NVOFE9PSIsInZhbHVlIjoieko0c2RqS1g5Vzdmdk13UEp0U3o2cmVZSmRaUW1sb2MvUTRrWVhsYUN1VHl4c2VtNDhFNEl0Rm4veG5pN2xjTHZDeHdTWlpPMVhLd0QveU52N0pzdlJJRTlhMHR2ZXFnT3YzSndTeThmM0ZiZUY2azdzQWdDVlErcFBJWXQyR2MiLCJtYWMiOiI1NmNmNThiNWYxZjM3ZjM5NTc4OGYxZDFhMzRiMTAyZDE2YjNmMzU4YzgzOWQ1YjE2YzcwY2ZhZTJiYjNjZTRlIiwidGFnIjoiIn0=',
        '_ga': 'GA1.1.624197644.1764170329',
        'dr-device-id': 'DVOW1GoogleIncMozilla/50(WindowsNT100Win64x64)AppleWebKit/53736(KHTMLlikeGecko)Chrome/142000Safari/53736',
        'dr-modelx': 'Web browser',
        'dr-platform': 'web',
        'platform-app-local': 'web',
        'dr-home-domain': 'https://web.diagvctech.com'
    }
    
    # LocalStorage data
    localstorage = {
        # Key 1: UUID với activetab và tag_states
        '6d91b619-b97c-451a-a765-9c0f0c06fb3a': {
            "activetab": "toc",
            "tag_states": {}
        },
        
        # Key 2: PDF.js history
        'pdfjs.history': {
            "files": [
                {
                    "fingerprint": "50dbfda2e7603245a756d54d1cf9d362",
                    "sidebarView": 0,
                    "page": 4,
                    "zoom": "page-width",
                    "scrollLeft": -10,
                    "scrollTop": 414,
                    "rotation": 0
                },
                {
                    "fingerprint": "60524b7e07e9e323c3903b4f6c1b39b3",
                    "sidebarView": 0,
                    "page": 1,
                    "zoom": "page-width",
                    "scrollLeft": -10,
                    "scrollTop": 797,
                    "rotation": 0
                },
                {
                    "fingerprint": "3552ffa8f17fb3d18e3bea3dd390e559",
                    "sidebarView": 2,
                    "page": 1,
                    "zoom": "page-width",
                    "scrollLeft": -12,
                    "scrollTop": 792,
                    "rotation": 0
                },
                {
                    "fingerprint": "5333e0f8eb6365ca59338a877002b8c3",
                    "sidebarView": 0,
                    "page": 1,
                    "zoom": "page-width",
                    "scrollLeft": -10,
                    "scrollTop": 797,
                    "rotation": 0
                },
                {
                    "fingerprint": "68c294414aea63c1e428f0b715b4b4a3",
                    "sidebarView": 2,
                    "page": 1,
                    "zoom": "page-width",
                    "scrollLeft": -12,
                    "scrollTop": 792,
                    "rotation": 0
                }
            ]
        },
        
        # Key 3: User details
        'userDetails': {
            "userId": 3082963,
            "username": "9053378124",
            "firstName": "MARK",
            "lastName": "TURNER",
            "email": "mark.turner92@gmail.com",
            "phoneNumber": "+1-905-337-8124",
            "userRole": {
                "roleId": 11,
                "roleName": "Administrator",
                "permissions": [
                    "view_cap",
                    "edit_user",
                    "remove_cap",
                    "add_sso_user",
                    "view_devices",
                    "expire_session"
                ]
            },
            "csiFlagged": False,
            "brandRefName": None
        }
    }
    
    # Chạy scraper
    result = scrape_with_localstorage(target_url, cookies, localstorage)
    
    print("\n" + "=" * 80)
    print("✅ HOÀN THÀNH")
    print("=" * 80)
    print(json.dumps(result, indent=2, ensure_ascii=False))
