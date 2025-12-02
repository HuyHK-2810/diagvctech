# AllData Crawler System

Hệ thống crawler tự động thu thập dữ liệu xe từ AllData API với Selenium và localStorage injection.

## 📋 Tính năng

- ✅ Tự động inject localStorage và cookies
- ✅ Crawl hierarchical: Year → Make → Model → Engine/Vehicle
- ✅ Lưu trữ vào SQLite database
- ✅ API-based crawling (nhanh hơn Selenium)
- ✅ Logging và error handling
- ✅ Query tool để phân tích dữ liệu
- ✅ Export sang JSON

## 🗂️ Cấu trúc Database

### Tables

1. **years** - Danh sách năm
   - `id`, `year`, `title`, `selection_link`, `makes_link`

2. **makes** - Danh sách hãng xe theo năm
   - `id`, `year`, `make_name`, `title`, `selection_link`, `models_link`, `engines_link`

3. **models** - Danh sách model theo hãng và năm
   - `id`, `year`, `make_name`, `model_name`, `title`, `selection_link`, `engines_link`

4. **vehicles** - Danh sách xe cụ thể (với engine)
   - `id`, `year`, `make_name`, `model_name`, `engine_name`, `vehicle_id`, `car_description`, `car_url`

5. **crawl_log** - Log quá trình crawl
   - `id`, `stage`, `year`, `make_name`, `model_name`, `status`, `message`, `created_at`

## 🚀 Cài đặt

```bash
# Install dependencies
pip install selenium requests

# Install Chrome driver (if not installed)
# Ubuntu/Debian:
sudo apt-get install chromium-chromedriver

# macOS:
brew install chromedriver
```

## 📖 Sử dụng

### 1. Chạy Crawler

```bash
# Crawl tất cả dữ liệu (từ năm 2024-2025)
python3 alldata_crawler_system.py

# Hoặc edit trong code để chọn năm:
# crawler.crawl_all(start_year=2020, end_year=2025)
```

### 2. Query Database

```bash
# Xem thống kê và query dữ liệu
python3 alldata_query_tool.py
```

### 3. Sử dụng Query Tool trong code

```python
from alldata_query_tool import AllDataQuery

query = AllDataQuery()

# Get all years
years = query.get_all_years()

# Get makes for 2024
makes = query.get_makes_by_year(2024)

# Get models for Toyota 2024
models = query.get_models_by_make(2024, 'Toyota')

# Get vehicles for Toyota Camry 2024
vehicles = query.get_vehicles_by_model(2024, 'Toyota', 'Camry')

# Search vehicles
results = query.search_vehicles('Camry')

# Get statistics
stats = query.get_statistics()

# Export to JSON
query.export_to_json('output.json')

query.close()
```

## 📊 Ví dụ Output

### Database Statistics
```
📊 ALLDATA DATABASE STATISTICS
================================================================================

📈 Overall Statistics:
   - Total Years: 2
   - Total Makes: 98
   - Total Models: 450
   - Total Vehicles: 1,234
   - Year Range: 2024 - 2025

🏆 Top 10 Makes by Vehicle Count:
   1. Toyota: 145 vehicles
   2. Ford Truck: 132 vehicles
   3. Chevrolet Truck: 128 vehicles
   ...
```

### Crawl Progress
```
🚀 STARTING COMPLETE CRAWL
================================================================================
🔍 CRAWLING YEARS
================================================================================
✅ Crawled 2 years

🔍 Crawling makes for year 2024...
  ✅ Found 49 makes for year 2024
  🔍 Crawling models for 2024 Toyota...
    ✅ Found 23 models for 2024 Toyota
    🔍 Crawling engines for 2024 Toyota Camry...
      ✅ Found 3 engines/vehicles
...

✅ CRAWL COMPLETE!
================================================================================
📊 Statistics:
   - Years crawled: 2
   - Makes crawled: 98
   - Models crawled: 450
   - Vehicles crawled: 1,234
   - Time elapsed: 245.67 seconds
   - Database: alldata_vehicles.db
================================================================================
```

## 🔧 Cấu hình

### Update Cookies

Nếu cookies hết hạn, cập nhật trong `alldata_crawler_system.py`:

```python
cookies = {
    'dr-token': 'YOUR_NEW_TOKEN',
    'device-access': 'YOUR_DEVICE_ACCESS',
    'fhost_session': 'YOUR_SESSION',
}
```

### Chọn năm crawl

```python
# Crawl specific years
crawler.crawl_all(start_year=2020, end_year=2025)

# Crawl all years
crawler.crawl_all()
```

## 📁 Files

- `alldata_crawler_system.py` - Main crawler
- `alldata_query_tool.py` - Database query tool
- `alldata_vehicles.db` - SQLite database (generated)
- `alldata_export.json` - JSON export (optional)

## 🔍 API Endpoints

Crawler sử dụng các API endpoints sau:

```
GET /ADAG/car-lookup/v3/years
GET /ADAG/car-lookup/v3/years/{year}/makes
GET /ADAG/car-lookup/v3/years/{year}/makes/{make}/models
GET /ADAG/car-lookup/v3/years/{year}/makes/{make}/models/{model}/engines
```

## ⚠️ Lưu ý

1. **Rate Limiting**: Script có delay 0.5s giữa các request để tránh bị block
2. **Cookies**: Cần update cookies khi hết hạn
3. **Single Device**: Chỉ đăng nhập được 1 thiết bị cùng lúc
4. **Database**: File `alldata_vehicles.db` sẽ tự động tạo

## 🎯 Roadmap

- [ ] Crawl repair data cho từng vehicle
- [ ] Crawl diagrams và specifications
- [ ] Export sang PostgreSQL
- [ ] Web UI để query dữ liệu
- [ ] API server để serve dữ liệu
- [ ] Incremental crawl (chỉ crawl dữ liệu mới)

## 📝 License

MIT
