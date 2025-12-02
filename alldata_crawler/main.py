"""
Main entry point for AllData crawler
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alldata_crawler.config import settings
from alldata_crawler.database.db import Database
from alldata_crawler.services.selenium_service import SeleniumService
from alldata_crawler.services.crawler_service import CrawlerService


def main():
    """Main execution"""
    print("="*80)
    print("🚀 ALLDATA CRAWLER")
    print("="*80)
    
    # Initialize database
    print("\n📊 Initializing database...")
    db = Database(settings.DB_PATH)
    db.connect()
    db.init_schema()
    print(f"✅ Database ready: {settings.DB_PATH}")
    
    # Initialize Selenium
    print("\n🌐 Initializing Selenium...")
    selenium = SeleniumService(
        cookies=settings.COOKIES,
        localstorage=settings.LOCALSTORAGE,
        headless=settings.SELENIUM_HEADLESS,
        timeout=settings.DEFAULT_TIMEOUT
    )
    selenium.setup_driver(
        user_agent=settings.SELENIUM_USER_AGENT,
        window_size=settings.SELENIUM_WINDOW_SIZE
    )
    
    # Inject authentication
    print("\n🔐 Injecting authentication...")
    selenium.inject_auth(settings.BASE_URL)
    
    # Initialize crawler
    print("\n🕷️  Initializing crawler...")
    crawler = CrawlerService(
        db=db,
        selenium=selenium,
        base_url=settings.BASE_URL,
        api_base_path=settings.API_BASE_PATH,
        api_params=settings.API_PARAMS,
        crawl_delay=settings.CRAWL_DELAY
    )
    
    try:
        # Start crawling
        crawler.crawl_all(
            start_year=settings.START_YEAR,
            end_year=settings.END_YEAR
        )
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Crawl interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        print("\n🧹 Cleaning up...")
        selenium.close()
        db.close()
        print("✅ Done!")


if __name__ == "__main__":
    main()
