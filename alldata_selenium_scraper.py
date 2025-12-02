#!/usr/bin/env python3
"""
AllData Vehicle Page Scraper using Selenium
Truy cập và phân tích trang vehicle details
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import json

def setup_driver():
    """Cấu hình Chrome driver với các options cần thiết"""
    chrome_options = Options()
    
    # Uncomment dòng dưới nếu muốn chạy headless (không hiển thị browser)
    # chrome_options.add_argument('--headless')
    
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--window-size=1920,1080')
    
    # User agent để tránh bị detect
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def add_cookies(driver, cookies_dict):
    """Thêm cookies vào browser"""
    driver.get("https://my-alldata.diagvctech.com")
    time.sleep(2)
    
    for name, value in cookies_dict.items():
        driver.add_cookie({
            'name': name,
            'value': value,
            'domain': '.diagvctech.com'
        })
    
    print("✅ Đã thêm cookies")

def scrape_vehicle_page(url, cookies=None):
    """
    Truy cập và scrape trang vehicle
    
    Args:
        url: URL của trang vehicle
        cookies: Dict chứa cookies để authenticate
    """
    driver = setup_driver()
    
    try:
        # Nếu có cookies, thêm vào trước
        if cookies:
            add_cookies(driver, cookies)
        
        # Truy cập trang
        print(f"🌐 Đang truy cập: {url}")
        driver.get(url)
        
        # Đợi trang load
        time.sleep(5)
        
        # Chụp screenshot
        screenshot_path = "/tmp/alldata_vehicle_page.png"
        driver.save_screenshot(screenshot_path)
        print(f"📸 Đã chụp screenshot: {screenshot_path}")
        
        # Lấy title
        page_title = driver.title
        print(f"📄 Page Title: {page_title}")
        
        # Lấy current URL (có thể bị redirect)
        current_url = driver.current_url
        print(f"🔗 Current URL: {current_url}")
        
        # Lấy page source
        page_source = driver.page_source
        
        # Lưu HTML
        html_path = "/tmp/alldata_vehicle_page.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(page_source)
        print(f"💾 Đã lưu HTML: {html_path}")
        
        # Thử lấy một số elements
        try:
            # Đợi body load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Tìm các elements quan trọng
            print("\n🔍 Phân tích elements:")
            
            # Tìm tất cả headings
            headings = driver.find_elements(By.CSS_SELECTOR, "h1, h2, h3")
            if headings:
                print(f"  - Tìm thấy {len(headings)} headings:")
                for h in headings[:5]:  # Chỉ hiển thị 5 cái đầu
                    print(f"    • {h.tag_name}: {h.text[:100]}")
            
            # Tìm các buttons
            buttons = driver.find_elements(By.TAG_NAME, "button")
            if buttons:
                print(f"  - Tìm thấy {len(buttons)} buttons")
            
            # Tìm các input fields
            inputs = driver.find_elements(By.TAG_NAME, "input")
            if inputs:
                print(f"  - Tìm thấy {len(inputs)} input fields")
            
            # Tìm các links
            links = driver.find_elements(By.TAG_NAME, "a")
            if links:
                print(f"  - Tìm thấy {len(links)} links")
            
            # Kiểm tra xem có error message không
            error_elements = driver.find_elements(By.CSS_SELECTOR, ".error, .msg, [class*='error']")
            if error_elements:
                print(f"\n⚠️  Tìm thấy {len(error_elements)} error elements:")
                for err in error_elements[:3]:
                    if err.text:
                        print(f"    • {err.text}")
            
            # Lấy toàn bộ text của body
            body = driver.find_element(By.TAG_NAME, "body")
            body_text = body.text
            
            # Lưu body text
            text_path = "/tmp/alldata_vehicle_page.txt"
            with open(text_path, 'w', encoding='utf-8') as f:
                f.write(body_text)
            print(f"\n💾 Đã lưu body text: {text_path}")
            
            # Hiển thị một phần text
            if body_text:
                print(f"\n📝 Body text preview (500 chars):")
                print(body_text[:500])
            
        except Exception as e:
            print(f"❌ Lỗi khi phân tích elements: {e}")
        
        # Đợi thêm để có thể xem browser (nếu không chạy headless)
        print("\n⏳ Đợi 10 giây để xem trang...")
        time.sleep(10)
        
        return {
            'title': page_title,
            'url': current_url,
            'screenshot': screenshot_path,
            'html': html_path,
            'text': text_path
        }
        
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        # Chụp screenshot lỗi
        try:
            driver.save_screenshot("/tmp/alldata_error.png")
            print("📸 Đã chụp screenshot lỗi: /tmp/alldata_error.png")
        except:
            pass
        raise
    
    finally:
        # Đóng browser
        print("\n🔚 Đóng browser...")
        driver.quit()

if __name__ == "__main__":
    # URL cần truy cập
    target_url = "https://my-alldata.diagvctech.com/migrate/repair/#/vehicle/65556"
    
    # Cookies để authenticate (lấy từ browser của bạn)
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
    
    print("=" * 80)
    print("🚀 ALLDATA VEHICLE PAGE SCRAPER")
    print("=" * 80)
    
    # Chạy scraper
    result = scrape_vehicle_page(target_url, cookies)
    
    print("\n" + "=" * 80)
    print("✅ HOÀN THÀNH")
    print("=" * 80)
    print(json.dumps(result, indent=2, ensure_ascii=False))
