"""
Crawler service for AllData
"""

import time
import urllib.parse
from typing import List, Dict, Optional

from ..database.db import Database
from ..services.selenium_service import SeleniumService


class CrawlerService:
    """Main crawler service"""
    
    def __init__(self, db: Database, selenium: SeleniumService, 
                 base_url: str, api_base_path: str, api_params: Dict,
                 crawl_delay: float = 0.3):
        self.db = db
        self.selenium = selenium
        self.base_url = base_url
        self.api_base_path = api_base_path
        self.api_params = api_params
        self.crawl_delay = crawl_delay
        
    def build_api_url(self, endpoint: str) -> str:
        """Build full API URL with parameters"""
        url = f"{self.base_url}{self.api_base_path}/{endpoint}"
        
        # Add query parameters
        params = []
        for key, value in self.api_params.items():
            params.append(f"{key}={value}")
        
        if params:
            url += "?" + "&".join(params)
        
        return url
    
    def crawl_years(self) -> List[Dict]:
        """Crawl all years"""
        print("\n" + "="*80)
        print("🔍 CRAWLING YEARS")
        print("="*80)
        
        url = self.build_api_url("years")
        data = self.selenium.fetch_json(url)
        
        if not data or 'items' not in data:
            print("❌ Failed to fetch years")
            return []
        
        years = []
        for item in data['items']:
            year_num = int(item['title'])
            year_data = {
                'year': year_num,
                'title': item['title'],
                'selection_link': item.get('selectionLink', ''),
                'makes_link': item.get('makesLink', '')
            }
            years.append(year_data)
            
            # Save to database
            self.db.insert_year(
                year_num, 
                year_data['title'],
                year_data['selection_link'],
                year_data['makes_link']
            )
            self.db.log_crawl('years', year=year_num, message=f'Year {year_num} crawled')
        
        print(f"✅ Crawled {len(years)} years")
        return years
    
    def crawl_makes_for_year(self, year: int) -> List[Dict]:
        """Crawl makes for a specific year"""
        print(f"\n🔍 Crawling makes for year {year}...")
        
        url = self.build_api_url(f"years/{year}/makes")
        data = self.selenium.fetch_json(url)
        
        if not data or 'items' not in data:
            print(f"  ❌ Failed to fetch makes for year {year}")
            return []
        
        makes = []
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
            
            # Save to database
            self.db.insert_make(
                year,
                make_data['make_name'],
                make_data['title'],
                make_data['selection_link'],
                make_data['models_link'],
                make_data['engines_link']
            )
            self.db.log_crawl('makes', year=year, make_name=make_data['make_name'],
                            message=f'Make {make_data["make_name"]} crawled')
        
        print(f"  ✅ Found {len(makes)} makes")
        return makes
    
    def crawl_models_for_make(self, year: int, make_name: str) -> List[Dict]:
        """Crawl models for a specific make"""
        print(f"  🔍 Crawling models for {year} {make_name}...")
        
        make_encoded = urllib.parse.quote(make_name)
        url = self.build_api_url(f"years/{year}/makes/{make_encoded}/models")
        data = self.selenium.fetch_json(url)
        
        if not data or 'items' not in data:
            print(f"    ❌ Failed to fetch models")
            return []
        
        models = []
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
            
            # Save to database
            self.db.insert_model(
                year,
                make_name,
                model_data['model_name'],
                model_data['title'],
                model_data['selection_link'],
                model_data['engines_link']
            )
            self.db.log_crawl('models', year=year, make_name=make_name,
                            model_name=model_data['model_name'],
                            message=f'Model {model_data["model_name"]} crawled')
        
        print(f"    ✅ Found {len(models)} models")
        return models
    
    def crawl_engines_for_model(self, year: int, make_name: str, model_name: str) -> List[Dict]:
        """Crawl engines/vehicles for a specific model"""
        print(f"    🔍 Crawling engines for {year} {make_name} {model_name}...")
        
        make_encoded = urllib.parse.quote(make_name)
        model_encoded = urllib.parse.quote(model_name)
        url = self.build_api_url(f"years/{year}/makes/{make_encoded}/models/{model_encoded}/engines")
        data = self.selenium.fetch_json(url)
        
        if not data or 'items' not in data:
            print(f"      ❌ Failed to fetch engines")
            return []
        
        vehicles = []
        for item in data['items']:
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
            
            # Save to database
            self.db.insert_vehicle(
                year,
                make_name,
                model_name,
                vehicle_data['engine_name'],
                vehicle_data['vehicle_id'],
                vehicle_data['car_description'],
                vehicle_data['car_url']
            )
            self.db.log_crawl('engines', year=year, make_name=make_name,
                            model_name=model_name,
                            message=f'Engine {vehicle_data["engine_name"]} crawled')
        
        print(f"      ✅ Found {len(vehicles)} engines/vehicles")
        return vehicles
    
    def crawl_all(self, start_year: Optional[int] = None, end_year: Optional[int] = None):
        """Crawl everything"""
        print("\n" + "="*80)
        print("🚀 STARTING COMPLETE CRAWL")
        print("="*80)
        
        start_time = time.time()
        
        # Crawl years
        years = self.crawl_years()
        
        # Filter years
        if start_year or end_year:
            years = [y for y in years if 
                    (not start_year or y['year'] >= start_year) and
                    (not end_year or y['year'] <= end_year)]
            print(f"\n📊 Filtered to {len(years)} years")
        
        total_makes = 0
        total_models = 0
        total_vehicles = 0
        
        # Crawl hierarchy
        for year_data in years:
            year = year_data['year']
            makes = self.crawl_makes_for_year(year)
            total_makes += len(makes)
            
            for make_data in makes:
                make_name = make_data['make_name']
                models = self.crawl_models_for_make(year, make_name)
                total_models += len(models)
                
                for model_data in models:
                    model_name = model_data['model_name']
                    vehicles = self.crawl_engines_for_model(year, make_name, model_name)
                    total_vehicles += len(vehicles)
                    
                    # Delay to avoid overwhelming
                    time.sleep(self.crawl_delay)
        
        elapsed_time = time.time() - start_time
        
        # Summary
        print("\n" + "="*80)
        print("✅ CRAWL COMPLETE!")
        print("="*80)
        print(f"📊 Statistics:")
        print(f"   - Years: {len(years)}")
        print(f"   - Makes: {total_makes}")
        print(f"   - Models: {total_models}")
        print(f"   - Vehicles: {total_vehicles}")
        print(f"   - Time: {elapsed_time:.2f}s")
        print("="*80)
