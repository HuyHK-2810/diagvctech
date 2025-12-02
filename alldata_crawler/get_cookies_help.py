#!/usr/bin/env python3
"""
Helper script to get fresh cookies from browser
"""

print("""
================================================================================
🍪 ALLDATA COOKIE HELPER
================================================================================

Để lấy cookies mới:

1. Mở Chrome/Firefox
2. Đăng nhập vào: https://web.diagvctech.com
3. Navigate đến: https://my-alldata.diagvctech.com/migrate/repair/
4. Mở DevTools (F12)
5. Vào tab "Application" (Chrome) hoặc "Storage" (Firefox)
6. Click vào "Cookies" → "https://my-alldata.diagvctech.com"
7. Copy các cookies sau:

   📋 Cần copy:
   - dr-token
   - device-access  
   - fhost_session

8. Paste vào file: alldata_crawler/config/settings.py

   COOKIES = {
       'dr-token': 'PASTE_HERE',
       'device-access': 'PASTE_HERE',
       'fhost_session': 'PASTE_HERE',
   }

9. Save file và chạy lại crawler:
   python3 -m alldata_crawler.main

================================================================================

⚠️  LƯU Ý:
- Cookies sẽ hết hạn sau một thời gian
- Chỉ đăng nhập được 1 thiết bị cùng lúc
- Nếu gặp lỗi "LOGGED_IN_ON_ANOTHER_DEVICE", cần reset device

================================================================================
""")
