#!/usr/bin/env python3
"""
AllData Complete Crawler System - Selenium Version
Crawl Year -> Make -> Model -> Vehicle Links using Selenium
"""

import json
import time
import sqlite3
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from datetime import datetime


class AllDataSeleniumCrawler:
    """Selenium-based crawler with localStorage injection"""
    
    def __init__(self, cookies: Dict[str, str], localstorage: Dict[str, any]):
        self.cookies = cookies
        self.localstorage = localstorage
        self.base_url = "https://my-alldata.diagvctech.com"
        self.driver = None
        self.db_conn = None
        self.wait = None
        
    def setup_driver(self, headless: bool = True):
        """Setup Chrome driver with options"""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36')
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)
        print("✅ Chrome driver initialized")
        
    def inject_localstorage(self):
        """Inject localStorage and cookies into browser"""
        if not self.driver:
            raise Exception("Driver not initialized")
            
        # Navigate to domain first
        self.driver.get(self.base_url)
        time.sleep(2)
        
        # Add cookies
        for name, value in self.cookies.items():
            try:
                self.driver.add_cookie({
                    'name': name,
                    'value': value,
                    'domain': '.diagvctech.com'
                })
            except Exception as e:
                print(f"⚠️  Failed to add cookie {name}: {e}")
        
        # Inject localStorage
        for key, value in self.localstorage.items():
            if isinstance(value, (dict, list)):
                value_str = json.dumps(value).replace('"', '\\"')
            else:
                value_str = str(value).replace('"', '\\"')
            
            script = f'window.localStorage.setItem("{key}", "{value_str}");'
            self.driver.execute_script(script)
        
        print("✅ LocalStorage and cookies injected")
    
    def setup_database(self, db_path: str = "alldata_vehicles.db"):
        """Setup SQLite database"""
        self.db_conn = sqlite3.connect(db_path)
        cursor = self.db_conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS years (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER UNIQUE NOT NULL,
                title TEXT,
                selection_link TEXT,
                makes_link TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS makes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER NOT NULL,
                make_name TEXT NOT NULL,
                title TEXT,
                selection_link TEXT,
                models_link TEXT,
                engines_link TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(year, make_name)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS models (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER NOT NULL,
                make_name TEXT NOT NULL,
                model_name TEXT NOT NULL,
                title TEXT,
                selection_link TEXT,
                engines_link TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(year, make_name, model_name)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER NOT NULL,
                make_name TEXT NOT NULL,
                model_name TEXT NOT NULL,
                engine_name TEXT,
                vehicle_id TEXT,
                car_description TEXT,
                car_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(year, make_name, model_name, engine_name)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crawl_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stage TEXT NOT NULL,
                year INTEGER,
                make_name TEXT,
                model_name TEXT,
                status TEXT,
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.db_conn.commit()
        print("✅ Database initialized")
    
    def fetch_json_via_selenium(self, url: str) -> Optional[Dict]:
        """Fetch JSON data via Selenium by navigating to URL"""
        try:
            self.driver.get(url)
            time.sleep(1)  # Wait for page to load
            
            # Get page source and parse as JSON
            page_source = self.driver.page_source
            
            # Extract JSON from <pre> tag or body
            try:
                # Try to find <pre> tag first (common for JSON responses)
                pre_element = self.driver.find_element(By.TAG_NAME, "pre")
                json_text = pre_element.text
            except NoSuchElementException:
                # If no <pre>, try body
                body_element = self.driver.find_element(By.TAG_NAME, "body")
                json_text = body_element.text
            
            # Parse JSON
            data = json.loads(json_text)
            return data
            
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse JSON from {url}")
            print(f"   Error: {e}")
            print(f"   Content preview: {json_text[:200] if 'json_text' in locals() else 'N/A'}")
            return None
        except Exception as e:
            print(f"❌ Error fetching {url}: {e}")
            return None
    
    def crawl_years(self) -> List[Dict]:
        """Crawl all available years"""
        print("\n" + "="*80)
        print("🔍 CRAWLING YEARS")
        print("="*80)
        
        url = f"{self.base_url}/external-api-alldata-com/ADAG/car-lookup/v3/years?locale=en_US&region=Region_1&has-repair-data=true"
        data = self.fetch_json_via_selenium(url)
        
        if not data or 'items' not in data:
            print("❌ Failed to fetch years")
            return []
        
        years = []
        cursor = self.db_conn.cursor()
        
        for item in data['items']:
            year_num = int(item['title'])
            year_data = {
                'year': year_num,
                'title': item['title'],
                'selection_link': item.get('selectionLink', ''),
                'makes_link': item.get('makesLink', '')
            }
            years.append(year_data)
            
            # Insert into database
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO years (year, title, selection_link, makes_link)
                    VALUES (?, ?, ?, ?)
                ''', (year_data['year'], year_data['title'], 
                      year_data['selection_link'], year_data['makes_link']))
                
                cursor.execute('''
                    INSERT INTO crawl_log (stage, year, status, message)
                    VALUES (?, ?, ?, ?)
                ''', ('years', year_num, 'success', f'Year {year_num} crawled'))
                
            except Exception as e:
                print(f"⚠️  Error inserting year {year_num}: {e}")
        
        self.db_conn.commit()
        print(f"✅ Crawled {len(years)} years")
        return years
    
    def crawl_makes_for_year(self, year: int) -> List[Dict]:
        """Crawl all makes for a specific year"""
        print(f"\n🔍 Crawling makes for year {year}...")
        
        url = f"{self.base_url}/external-api-alldata-com/ADAG/car-lookup/v3/years/{year}/makes?locale=en_US&region=Region_1&has-repair-data=true"
        data = self.fetch_json_via_selenium(url)
        
        if not data or 'items' not in data:
            print(f"❌ Failed to fetch makes for year {year}")
            return []
        
        makes = []
        cursor = self.db_conn.cursor()
        
        for item in data['items']:
            make_data = {
                'year': year,
                'make_name': item['title'],
                'title': item['title'],
                'selection_link': item.get('selectionLink', ''),
                'models_link': item.get('modelsLink', ''),
                'engines_link': item.get('enginesLink', '')
            }
            makes.append(make_data)
            
            # Insert into database
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO makes 
                    (year, make_name, title, selection_link, models_link, engines_link)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (make_data['year'], make_data['make_name'], make_data['title'],
                      make_data['selection_link'], make_data['models_link'], 
                      make_data['engines_link']))
                
                cursor.execute('''
                    INSERT INTO crawl_log (stage, year, make_name, status, message)
                    VALUES (?, ?, ?, ?, ?)
                ''', ('makes', year, make_data['make_name'], 'success', 
                      f'Make {make_data["make_name"]} for year {year} crawled'))
                
            except Exception as e:
                print(f"⚠️  Error inserting make {make_data['make_name']}: {e}")
        
        self.db_conn.commit()
        print(f"  ✅ Found {len(makes)} makes for year {year}")
        return makes
    
    def crawl_models_for_make(self, year: int, make_name: str) -> List[Dict]:
        """Crawl all models for a specific make and year"""
        print(f"  🔍 Crawling models for {year} {make_name}...")
        
        # URL encode make name
        import urllib.parse
        make_encoded = urllib.parse.quote(make_name)
        
        url = f"{self.base_url}/external-api-alldata-com/ADAG/car-lookup/v3/years/{year}/makes/{make_encoded}/models?locale=en_US&has-repair-data=true"
        data = self.fetch_json_via_selenium(url)
        
        if not data or 'items' not in data:
            print(f"    ❌ Failed to fetch models for {year} {make_name}")
            return []
        
        models = []
        cursor = self.db_conn.cursor()
        
        for item in data['items']:
            model_data = {
                'year': year,
                'make_name': make_name,
                'model_name': item['title'],
                'title': item['title'],
                'selection_link': item.get('selectionLink', ''),
                'engines_link': item.get('enginesLink', '')
            }
            models.append(model_data)
            
            # Insert into database
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO models 
                    (year, make_name, model_name, title, selection_link, engines_link)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (model_data['year'], model_data['make_name'], model_data['model_name'],
                      model_data['title'], model_data['selection_link'], 
                      model_data['engines_link']))
                
                cursor.execute('''
                    INSERT INTO crawl_log (stage, year, make_name, model_name, status, message)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', ('models', year, make_name, model_data['model_name'], 'success',
                      f'Model {model_data["model_name"]} crawled'))
                
            except Exception as e:
                print(f"    ⚠️  Error inserting model {model_data['model_name']}: {e}")
        
        self.db_conn.commit()
        print(f"    ✅ Found {len(models)} models for {year} {make_name}")
        return models
    
    def crawl_engines_for_model(self, year: int, make_name: str, model_name: str) -> List[Dict]:
        """Crawl all engines/vehicles for a specific model"""
        print(f"    🔍 Crawling engines for {year} {make_name} {model_name}...")
        
        import urllib.parse
        make_encoded = urllib.parse.quote(make_name)
        model_encoded = urllib.parse.quote(model_name)
        
        url = f"{self.base_url}/external-api-alldata-com/ADAG/car-lookup/v3/years/{year}/makes/{make_encoded}/models/{model_encoded}/engines?locale=en_US&has-repair-data=true"
        data = self.fetch_json_via_selenium(url)
        
        if not data or 'items' not in data:
            print(f"      ❌ Failed to fetch engines for {year} {make_name} {model_name}")
            return []
        
        vehicles = []
        cursor = self.db_conn.cursor()
        
        for item in data['items']:
            # Extract vehicle info from carLink
            car_link = item.get('carLink', {})
            
            vehicle_data = {
                'year': year,
                'make_name': make_name,
                'model_name': model_name,
                'engine_name': item['title'],
                'vehicle_id': car_link.get('carId'),
                'car_description': car_link.get('carDescription'),
                'car_url': car_link.get('carUrl')
            }
            vehicles.append(vehicle_data)
            
            # Insert into database
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO vehicles 
                    (year, make_name, model_name, engine_name, vehicle_id, car_description, car_url)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (vehicle_data['year'], vehicle_data['make_name'], 
                      vehicle_data['model_name'], vehicle_data['engine_name'],
                      vehicle_data['vehicle_id'], vehicle_data['car_description'],
                      vehicle_data['car_url']))
                
                cursor.execute('''
                    INSERT INTO crawl_log (stage, year, make_name, model_name, status, message)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', ('engines', year, make_name, model_name, 'success',
                      f'Engine {vehicle_data["engine_name"]} crawled'))
                
            except Exception as e:
                print(f"      ⚠️  Error inserting vehicle: {e}")
        
        self.db_conn.commit()
        print(f"      ✅ Found {len(vehicles)} engines/vehicles")
        return vehicles
    
    def crawl_all(self, start_year: Optional[int] = None, end_year: Optional[int] = None):
        """Crawl everything: Years -> Makes -> Models -> Engines"""
        print("\n" + "="*80)
        print("🚀 STARTING COMPLETE CRAWL (SELENIUM MODE)")
        print("="*80)
        
        start_time = time.time()
        
        # Step 1: Crawl years
        years = self.crawl_years()
        
        # Filter years if specified
        if start_year or end_year:
            years = [y for y in years if 
                    (not start_year or y['year'] >= start_year) and
                    (not end_year or y['year'] <= end_year)]
            print(f"\n📊 Filtered to {len(years)} years (from {start_year} to {end_year})")
        
        total_makes = 0
        total_models = 0
        total_vehicles = 0
        
        # Step 2: For each year, crawl makes
        for year_data in years:
            year = year_data['year']
            makes = self.crawl_makes_for_year(year)
            total_makes += len(makes)
            
            # Step 3: For each make, crawl models
            for make_data in makes:
                make_name = make_data['make_name']
                models = self.crawl_models_for_make(year, make_name)
                total_models += len(models)
                
                # Step 4: For each model, crawl engines/vehicles
                for model_data in models:
                    model_name = model_data['model_name']
                    vehicles = self.crawl_engines_for_model(year, make_name, model_name)
                    total_vehicles += len(vehicles)
                    
                    # Small delay to avoid overwhelming the browser
                    time.sleep(0.3)
        
        elapsed_time = time.time() - start_time
        
        # Summary
        print("\n" + "="*80)
        print("✅ CRAWL COMPLETE!")
        print("="*80)
        print(f"📊 Statistics:")
        print(f"   - Years crawled: {len(years)}")
        print(f"   - Makes crawled: {total_makes}")
        print(f"   - Models crawled: {total_models}")
        print(f"   - Vehicles crawled: {total_vehicles}")
        print(f"   - Time elapsed: {elapsed_time:.2f} seconds")
        print(f"   - Database: alldata_vehicles.db")
        print("="*80)
    
    def close(self):
        """Cleanup resources"""
        if self.driver:
            self.driver.quit()
            print("✅ Browser closed")
        
        if self.db_conn:
            self.db_conn.close()
            print("✅ Database connection closed")


def main():
    """Main execution"""
    
    # Cookies for authentication
    cookies = {
        'dr-token': 'lSOEAfxnvyT4QxP5QwWf0VJvVezH7b0G4HYvW9Ik',
        'device-access': 'hV6YFJwNqXZA3lixsI4nwG05QiTW5Dvc',
        'fhost_session': 'eyJpdiI6Imtpb0tBYlUvK3YxVEpPWENmc1NVOFE9PSIsInZhbHVlIjoieko0c2RqS1g5Vzdmdk13UEp0U3o2cmVZSmRaUW1sb2MvUTRrWVhsYUN1VHl4c2VtNDhFNEl0Rm4veG5pN2xjTHZDeHdTWlpPMVhLd0QveU52N0pzdlJJRTlhMHR2ZXFnT3YzSndTeThmM0ZiZUY2azdzQWdDVlErcFBJWXQyR2MiLCJtYWMiOiI1NmNmNThiNWYxZjM3ZjM5NTc4OGYxZDFhMzRiMTAyZDE2YjNmMzU4YzgzOWQ1YjE2YzcwY2ZhZTJiYjNjZTRlIiwidGFnIjoiIn0=',
        '_ga': 'GA1.1.624197644.1764170329',
    }
    
    # LocalStorage data
    localstorage = {
        '6d91b619-b97c-451a-a765-9c0f0c06fb3a': {
            "activetab": "toc",
            "tag_states": {}
        },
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
                    "view_cap", "edit_user", "remove_cap",
                    "add_sso_user", "view_devices", "expire_session"
                ]
            },
            "csiFlagged": False,
            "brandRefName": None
        }
    }
    
    # Initialize crawler
    crawler = AllDataSeleniumCrawler(cookies, localstorage)
    
    try:
        # Setup
        crawler.setup_driver(headless=True)  # Set to False to see browser
        crawler.inject_localstorage()
        crawler.setup_database()
        
        # Crawl all data
        # Start with just 2025 for testing
        crawler.crawl_all(start_year=2025, end_year=2025)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        crawler.close()


if __name__ == "__main__":
    main()
