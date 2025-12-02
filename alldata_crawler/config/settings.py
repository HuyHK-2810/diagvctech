# AllData Crawler Configuration

# Authentication
COOKIES = {
    'dr-token': 'YOUR_DR_TOKEN_HERE',
    'device-access': 'YOUR_DEVICE_ACCESS_HERE',
    'fhost_session': 'YOUR_FHOST_SESSION_HERE',
    '_ga': 'GA1.1.624197644.1764170329',
}

# LocalStorage
LOCALSTORAGE = {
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

# URLs
BASE_URL = "https://my-alldata.diagvctech.com"
API_BASE_PATH = "/external-api-alldata-com/ADAG/car-lookup/v3"

# API Parameters
API_PARAMS = {
    'locale': 'en_US',
    'region': 'Region_1',
    'has-repair-data': 'true'
}

# Database
DB_PATH = "alldata_vehicles.db"

# Selenium Settings
SELENIUM_HEADLESS = True
SELENIUM_WINDOW_SIZE = "1920,1080"
SELENIUM_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"

# Crawl Settings
CRAWL_DELAY = 0.3  # Delay between requests in seconds
DEFAULT_TIMEOUT = 10  # Selenium wait timeout in seconds

# Year Range (None = all years)
START_YEAR = 2024
END_YEAR = 2025
