"""
Database models and schema
"""

import sqlite3
from typing import Optional
from datetime import datetime


class Database:
    """Database manager for AllData crawler"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None
        
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            
    def init_schema(self):
        """Initialize database schema"""
        cursor = self.conn.cursor()
        
        # Years table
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
        
        # Makes table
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
                UNIQUE(year, make_name),
                FOREIGN KEY (year) REFERENCES years(year)
            )
        ''')
        
        # Models table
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
                UNIQUE(year, make_name, model_name),
                FOREIGN KEY (year, make_name) REFERENCES makes(year, make_name)
            )
        ''')
        
        # Vehicles table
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
                UNIQUE(year, make_name, model_name, engine_name),
                FOREIGN KEY (year, make_name, model_name) 
                    REFERENCES models(year, make_name, model_name)
            )
        ''')
        
        # Crawl log table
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
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_makes_year ON makes(year)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_models_year_make ON models(year, make_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_vehicles_year_make_model ON vehicles(year, make_name, model_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_crawl_log_stage ON crawl_log(stage)')
        
        self.conn.commit()
        
    def insert_year(self, year: int, title: str, selection_link: str, makes_link: str):
        """Insert year record"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO years (year, title, selection_link, makes_link)
            VALUES (?, ?, ?, ?)
        ''', (year, title, selection_link, makes_link))
        self.conn.commit()
        
    def insert_make(self, year: int, make_name: str, title: str, 
                   selection_link: str, models_link: str, engines_link: str):
        """Insert make record"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO makes 
            (year, make_name, title, selection_link, models_link, engines_link)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (year, make_name, title, selection_link, models_link, engines_link))
        self.conn.commit()
        
    def insert_model(self, year: int, make_name: str, model_name: str,
                    title: str, selection_link: str, engines_link: str):
        """Insert model record"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO models 
            (year, make_name, model_name, title, selection_link, engines_link)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (year, make_name, model_name, title, selection_link, engines_link))
        self.conn.commit()
        
    def insert_vehicle(self, year: int, make_name: str, model_name: str,
                      engine_name: str, vehicle_id: Optional[str],
                      car_description: Optional[str], car_url: Optional[str]):
        """Insert vehicle record"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO vehicles 
            (year, make_name, model_name, engine_name, vehicle_id, car_description, car_url)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (year, make_name, model_name, engine_name, vehicle_id, car_description, car_url))
        self.conn.commit()
        
    def log_crawl(self, stage: str, year: Optional[int] = None, 
                 make_name: Optional[str] = None, model_name: Optional[str] = None,
                 status: str = 'success', message: str = ''):
        """Log crawl activity"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO crawl_log (stage, year, make_name, model_name, status, message)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (stage, year, make_name, model_name, status, message))
        self.conn.commit()
