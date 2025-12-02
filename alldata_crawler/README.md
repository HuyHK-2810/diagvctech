# AllData Crawler

Hệ thống crawler tự động thu thập dữ liệu xe từ AllData với Selenium và localStorage injection.

## 📁 Cấu trúc Project

```
alldata_crawler/
├── config/
│   ├── __init__.py
│   └── settings.py          # Cấu hình: cookies, localStorage, URLs
├── database/
│   ├── __init__.py
│   └── db.py                # Database models và operations
├── services/
│   ├── __init__.py
│   ├── selenium_service.py  # Selenium automation
│   └── crawler_service.py   # Crawling logic
├── models/                  # (Reserved for future use)
├── utils/                   # (Reserved for future use)
├── __init__.py
└── main.py                  # Entry point
```

## 🚀 Cài đặt

```bash
# Install dependencies
pip install selenium

# Install Chrome driver
sudo apt-get install chromium-chromedriver  # Ubuntu/Debian
# OR
brew install chromedriver  # macOS
```

## ⚙️ Cấu hình

### 1. Lấy Cookies mới

1. Mở browser và đăng nhập vào https://web.diagvctech.com
2. Navigate đến https://my-alldata.diagvctech.com/migrate/repair/
3. Mở DevTools (F12) → Application → Cookies
4. Copy các cookies sau:
   - `dr-token`
   - `device-access`
   - `fhost_session`

### 2. Update config

Mở file `alldata_crawler/config/settings.py` và update:

```python
COOKIES = {
    'dr-token': 'YOUR_DR_TOKEN_HERE',
    'device-access': 'YOUR_DEVICE_ACCESS_HERE',
    'fhost_session': 'YOUR_FHOST_SESSION_HERE',
}
```

### 3. Chọn năm crawl

```python
START_YEAR = 2024  # Năm bắt đầu
END_YEAR = 2025    # Năm kết thúc
```

## 📖 Sử dụng

### Chạy Crawler

```bash
cd /home/huyhk/huyhkGit/diagvctech
python3 -m alldata_crawler.main
```

### Xem Browser (Debug mode)

Trong `settings.py`, đổi:
```python
SELENIUM_HEADLESS = False  # Hiển thị browser
```

## 📊 Database Schema

### Tables

1. **years** - Danh sách năm
2. **makes** - Hãng xe theo năm
3. **models** - Model theo hãng
4. **vehicles** - Xe cụ thể (với engine)
5. **crawl_log** - Log quá trình crawl

### Query Database

```python
import sqlite3

conn = sqlite3.connect('alldata_vehicles.db')
cursor = conn.cursor()

# Get all years
cursor.execute("SELECT * FROM years")
years = cursor.fetchall()

# Get makes for 2024
cursor.execute("SELECT * FROM makes WHERE year = 2024")
makes = cursor.fetchall()

# Get vehicles for Toyota Camry 2024
cursor.execute("""
    SELECT * FROM vehicles 
    WHERE year = 2024 
    AND make_name = 'Toyota' 
    AND model_name = 'Camry'
""")
vehicles = cursor.fetchall()

conn.close()
```

## 🔧 Modules

### config/settings.py
- Centralized configuration
- Cookies và localStorage
- API endpoints và parameters
- Selenium settings

### database/db.py
- Database connection
- Schema initialization
- CRUD operations
- Logging

### services/selenium_service.py
- Browser automation
- Cookie injection
- LocalStorage injection
- JSON fetching

### services/crawler_service.py
- Hierarchical crawling logic
- Year → Make → Model → Engine
- Database integration
- Progress logging

### main.py
- Entry point
- Service orchestration
- Error handling
- Cleanup

## 📝 Workflow

```
1. Initialize Database
   ↓
2. Setup Selenium Driver
   ↓
3. Inject Cookies + LocalStorage
   ↓
4. Crawl Years
   ↓
5. For each Year:
   ├─ Crawl Makes
   ├─ For each Make:
   │  ├─ Crawl Models
   │  └─ For each Model:
   │     └─ Crawl Engines/Vehicles
   ↓
6. Save to Database
   ↓
7. Cleanup
```

## ⚠️ Lưu ý

1. **Cookies hết hạn**: Cần update cookies khi hết hạn
2. **Single device**: Chỉ đăng nhập 1 thiết bị cùng lúc
3. **Rate limiting**: Có delay 0.3s giữa requests
4. **LocalStorage**: Đã được inject tự động

## 🐛 Troubleshooting

### Lỗi "ERROR_LOGGED_IN_ON_ANOTHER_DEVICE"
- Đăng xuất khỏi thiết bị khác
- Hoặc click "Send email reset devices"
- Update cookies mới

### Lỗi "Failed to parse JSON"
- Cookies đã hết hạn
- Update cookies mới từ browser

### Browser không mở
- Check Chrome driver đã cài đặt
- Set `SELENIUM_HEADLESS = False` để debug

## 📈 Output Example

```
================================================================================
🚀 ALLDATA CRAWLER
================================================================================

📊 Initializing database...
✅ Database ready: alldata_vehicles.db

🌐 Initializing Selenium...
✅ Chrome driver initialized

🔐 Injecting authentication...
🌐 Navigating to https://my-alldata.diagvctech.com...
🍪 Injecting cookies...
  ✅ Cookie: dr-token
  ✅ Cookie: device-access
  ✅ Cookie: fhost_session
💾 Injecting localStorage...
  ✅ LocalStorage: 6d91b619-b97c-451a-a765-9c0f0c06fb3a
  ✅ LocalStorage: userDetails

🔍 Verifying localStorage...
  ✅ 6d91b619-b97c-451a-a765-9c0f0c06fb3a: {"activetab":"toc","tag_states":{}}...
  ✅ userDetails: {"userId":3082963,"username":"9053378124"...

✅ Authentication injected successfully

🕷️  Initializing crawler...

================================================================================
🚀 STARTING COMPLETE CRAWL
================================================================================

================================================================================
🔍 CRAWLING YEARS
================================================================================
📡 Fetching: https://my-alldata.diagvctech.com/...
  ✅ Success
✅ Crawled 2 years

🔍 Crawling makes for year 2024...
📡 Fetching: https://my-alldata.diagvctech.com/...
  ✅ Success
  ✅ Found 49 makes

  🔍 Crawling models for 2024 Toyota...
  📡 Fetching: https://my-alldata.diagvctech.com/...
    ✅ Success
    ✅ Found 23 models

    🔍 Crawling engines for 2024 Toyota Camry...
    📡 Fetching: https://my-alldata.diagvctech.com/...
      ✅ Success
      ✅ Found 3 engines/vehicles

...

================================================================================
✅ CRAWL COMPLETE!
================================================================================
📊 Statistics:
   - Years: 2
   - Makes: 98
   - Models: 450
   - Vehicles: 1,234
   - Time: 245.67s
================================================================================
```

## 📄 License

MIT
