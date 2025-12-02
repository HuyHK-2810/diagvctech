#!/usr/bin/env python3
"""
AllData Database Query Tool
Query and analyze crawled data
"""

import sqlite3
import json
from typing import List, Dict, Optional
from datetime import datetime


class AllDataQuery:
    """Query tool for AllData database"""
    
    def __init__(self, db_path: str = "alldata_vehicles.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    
    def get_all_years(self) -> List[Dict]:
        """Get all years"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM years ORDER BY year DESC")
        return [dict(row) for row in cursor.fetchall()]
    
    def get_makes_by_year(self, year: int) -> List[Dict]:
        """Get all makes for a specific year"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM makes 
            WHERE year = ? 
            ORDER BY make_name
        """, (year,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_models_by_make(self, year: int, make_name: str) -> List[Dict]:
        """Get all models for a specific make and year"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM models 
            WHERE year = ? AND make_name = ? 
            ORDER BY model_name
        """, (year, make_name))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_vehicles_by_model(self, year: int, make_name: str, model_name: str) -> List[Dict]:
        """Get all vehicles for a specific model"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM vehicles 
            WHERE year = ? AND make_name = ? AND model_name = ?
            ORDER BY engine_name
        """, (year, make_name, model_name))
        return [dict(row) for row in cursor.fetchall()]
    
    def search_vehicles(self, keyword: str) -> List[Dict]:
        """Search vehicles by keyword"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM vehicles 
            WHERE make_name LIKE ? 
               OR model_name LIKE ? 
               OR engine_name LIKE ?
            ORDER BY year DESC, make_name, model_name
        """, (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        cursor = self.conn.cursor()
        
        stats = {}
        
        # Count years
        cursor.execute("SELECT COUNT(*) as count FROM years")
        stats['total_years'] = cursor.fetchone()['count']
        
        # Count makes
        cursor.execute("SELECT COUNT(*) as count FROM makes")
        stats['total_makes'] = cursor.fetchone()['count']
        
        # Count models
        cursor.execute("SELECT COUNT(*) as count FROM models")
        stats['total_models'] = cursor.fetchone()['count']
        
        # Count vehicles
        cursor.execute("SELECT COUNT(*) as count FROM vehicles")
        stats['total_vehicles'] = cursor.fetchone()['count']
        
        # Year range
        cursor.execute("SELECT MIN(year) as min_year, MAX(year) as max_year FROM years")
        row = cursor.fetchone()
        stats['year_range'] = f"{row['min_year']} - {row['max_year']}"
        
        # Top makes by vehicle count
        cursor.execute("""
            SELECT make_name, COUNT(*) as count 
            FROM vehicles 
            GROUP BY make_name 
            ORDER BY count DESC 
            LIMIT 10
        """)
        stats['top_makes'] = [dict(row) for row in cursor.fetchall()]
        
        return stats
    
    def export_to_json(self, output_file: str = "alldata_export.json"):
        """Export entire database to JSON"""
        data = {
            'years': self.get_all_years(),
            'makes': [],
            'models': [],
            'vehicles': []
        }
        
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT * FROM makes ORDER BY year, make_name")
        data['makes'] = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute("SELECT * FROM models ORDER BY year, make_name, model_name")
        data['models'] = [dict(row) for row in cursor.fetchall()]
        
        cursor.execute("SELECT * FROM vehicles ORDER BY year, make_name, model_name, engine_name")
        data['vehicles'] = [dict(row) for row in cursor.fetchall()]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Exported to {output_file}")
        return output_file
    
    def get_crawl_log(self, limit: int = 100) -> List[Dict]:
        """Get recent crawl log entries"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM crawl_log 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def close(self):
        """Close database connection"""
        self.conn.close()


def main():
    """Demo queries"""
    query = AllDataQuery()
    
    try:
        print("="*80)
        print("📊 ALLDATA DATABASE STATISTICS")
        print("="*80)
        
        stats = query.get_statistics()
        print(f"\n📈 Overall Statistics:")
        print(f"   - Total Years: {stats['total_years']}")
        print(f"   - Total Makes: {stats['total_makes']}")
        print(f"   - Total Models: {stats['total_models']}")
        print(f"   - Total Vehicles: {stats['total_vehicles']}")
        print(f"   - Year Range: {stats['year_range']}")
        
        print(f"\n🏆 Top 10 Makes by Vehicle Count:")
        for i, make in enumerate(stats['top_makes'], 1):
            print(f"   {i}. {make['make_name']}: {make['count']} vehicles")
        
        # Example: Get all years
        print(f"\n📅 Available Years:")
        years = query.get_all_years()
        for year in years[:10]:  # Show first 10
            print(f"   - {year['year']}")
        
        # Example: Get makes for 2024
        print(f"\n🚗 Makes for 2024:")
        makes_2024 = query.get_makes_by_year(2024)
        for make in makes_2024[:10]:  # Show first 10
            print(f"   - {make['make_name']}")
        
        # Example: Search for Toyota
        print(f"\n🔍 Search results for 'Toyota':")
        toyota_vehicles = query.search_vehicles('Toyota')
        for vehicle in toyota_vehicles[:5]:  # Show first 5
            print(f"   - {vehicle['year']} {vehicle['make_name']} {vehicle['model_name']} - {vehicle['engine_name']}")
        
        # Export to JSON
        print(f"\n💾 Exporting to JSON...")
        query.export_to_json()
        
    finally:
        query.close()


if __name__ == "__main__":
    main()
