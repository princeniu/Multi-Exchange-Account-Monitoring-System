import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 账户启用配置（默认值为False）
ENABLE_BINANCE_MAIN = os.getenv('ENABLE_BINANCE_MAIN', 'true').lower() == 'true'
ENABLE_BINANCE_SUB = os.getenv('ENABLE_BINANCE_SUB', 'true').lower() == 'true'
ENABLE_BYBIT_MAIN = os.getenv('ENABLE_BYBIT_MAIN', 'true').lower() == 'true'
ENABLE_BYBIT_SUB = os.getenv('ENABLE_BYBIT_SUB', 'false').lower() == 'true'
ENABLE_GATEIO_MAIN = os.getenv('ENABLE_GATEIO_MAIN', 'true').lower() == 'true'
ENABLE_GATEIO_SUB = os.getenv('ENABLE_GATEIO_SUB', 'false').lower() == 'true'

# 主账户API配置
BINANCE_API_KEY = os.getenv('BINANCE_API_KEY')
BINANCE_API_SECRET = os.getenv('BINANCE_API_SECRET')

# 子账户API配置
SUB_ACCOUNT_API_KEY = os.getenv('SUB_ACCOUNT_API_KEY')
SUB_ACCOUNT_API_SECRET = os.getenv('SUB_ACCOUNT_API_SECRET')

# Bybit API配置
BYBIT_API_KEY = os.getenv('BYBIT_API_KEY')
BYBIT_API_SECRET = os.getenv('BYBIT_API_SECRET')
BYBIT_SUB_API_KEY = os.getenv('BYBIT_SUB_API_KEY')
BYBIT_SUB_API_SECRET = os.getenv('BYBIT_SUB_API_SECRET')

# Gate.io API配置
GATEIO_API_KEY = os.getenv('GATEIO_API_KEY')
GATEIO_API_SECRET = os.getenv('GATEIO_API_SECRET')
GATEIO_SUB_API_KEY = os.getenv('GATEIO_SUB_API_KEY')
GATEIO_SUB_API_SECRET = os.getenv('GATEIO_SUB_API_SECRET')

# 飞书配置
FEISHU_WEBHOOK_URL = os.getenv('FEISHU_WEBHOOK_URL')

# 监控配置
NOTIFY_INTERVAL = int(os.getenv('NOTIFY_INTERVAL'))
DAILY_REPORT_TIME = os.getenv('DAILY_REPORT_TIME')

# 主账户配置
MAIN_ACCOUNT_CONFIG = {
    'name': '币安主账户',
    'apiKey': BINANCE_API_KEY,
    'secret': BINANCE_API_SECRET,
    'enableRateLimit': True,
    'options': {
        'defaultType': 'future'
    }
}

# 子账户配置
SUB_ACCOUNT_CONFIG = {
    'name': '币安子账户',
    'apiKey': SUB_ACCOUNT_API_KEY,
    'secret': SUB_ACCOUNT_API_SECRET,
    'enableRateLimit': True,
    'options': {
        'defaultType': 'future'
    }
}

# Bybit主账户配置
BYBIT_MAIN_ACCOUNT_CONFIG = {
    'name': 'Bybit主账户',
    'apiKey': BYBIT_API_KEY,
    'secret': BYBIT_API_SECRET,
    'enableRateLimit': True,
    'options': {
        'defaultType': 'future'
    }
}

# Bybit子账户配置
BYBIT_SUB_ACCOUNT_CONFIG = {
    'name': 'Bybit子账户',
    'apiKey': BYBIT_SUB_API_KEY,
    'secret': BYBIT_SUB_API_SECRET,
    'enableRateLimit': True,
    'options': {
        'defaultType': 'future'
    }
}

# Gate.io主账户配置
GATEIO_MAIN_ACCOUNT_CONFIG = {
    'name': 'Gate.io主账户',
    'apiKey': GATEIO_API_KEY,
    'secret': GATEIO_API_SECRET,
    'enableRateLimit': True,
    'options': {
        'defaultType': 'future'
    }
}

# Gate.io子账户配置
GATEIO_SUB_ACCOUNT_CONFIG = {
    'name': 'Gate.io子账户',
    'apiKey': GATEIO_SUB_API_KEY,
    'secret': GATEIO_SUB_API_SECRET,
    'enableRateLimit': True,
    'options': {
        'defaultType': 'future'
    }
} 