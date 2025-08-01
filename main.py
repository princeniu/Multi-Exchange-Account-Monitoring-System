from binance_client import BinanceClient
from bybit_client import BybitClient
from gateio_client import GateioClient
from services.feishu_service import FeishuNotifier
from scheduler import TaskScheduler
from config import (
    NOTIFY_INTERVAL, DAILY_REPORT_TIME,
    MAIN_ACCOUNT_CONFIG, SUB_ACCOUNT_CONFIG,
    BYBIT_MAIN_ACCOUNT_CONFIG, BYBIT_SUB_ACCOUNT_CONFIG,
    GATEIO_MAIN_ACCOUNT_CONFIG, GATEIO_SUB_ACCOUNT_CONFIG,
    ENABLE_BINANCE_MAIN, ENABLE_BINANCE_SUB, 
    ENABLE_BYBIT_MAIN, ENABLE_BYBIT_SUB,
    ENABLE_GATEIO_MAIN, ENABLE_GATEIO_SUB
)
from services.telegram_service import TelegramService
import os
import asyncio
import threading
from dotenv import load_dotenv

def main():
    # 确保在此处再次加载.env文件，解决环境变量加载顺序问题
    load_dotenv()
    
    # 创建所有交易所账户的客户端
    accounts = []
    
    # 币安账户
    if ENABLE_BINANCE_MAIN and os.getenv('BINANCE_API_KEY') and os.getenv('BINANCE_API_SECRET'):
        main_account = BinanceClient(MAIN_ACCOUNT_CONFIG.copy())
        accounts.append(main_account)
        print(f"已启用 {MAIN_ACCOUNT_CONFIG['name']}")
    
    if ENABLE_BINANCE_SUB and os.getenv('SUB_ACCOUNT_API_KEY') and os.getenv('SUB_ACCOUNT_API_SECRET'):
        sub_account = BinanceClient(SUB_ACCOUNT_CONFIG.copy())
        accounts.append(sub_account)
        print(f"已启用 {SUB_ACCOUNT_CONFIG['name']}")
    
    # Bybit账户
    if ENABLE_BYBIT_MAIN and os.getenv('BYBIT_API_KEY') and os.getenv('BYBIT_API_SECRET'):
        bybit_main_account = BybitClient(BYBIT_MAIN_ACCOUNT_CONFIG.copy())
        accounts.append(bybit_main_account)
        print(f"已启用 {BYBIT_MAIN_ACCOUNT_CONFIG['name']}")
    
    if ENABLE_BYBIT_SUB and os.getenv('BYBIT_SUB_API_KEY') and os.getenv('BYBIT_SUB_API_SECRET'):
        bybit_sub_account = BybitClient(BYBIT_SUB_ACCOUNT_CONFIG.copy())
        accounts.append(bybit_sub_account)
        print(f"已启用 {BYBIT_SUB_ACCOUNT_CONFIG['name']}")
    
    # Gate.io账户  
    if ENABLE_GATEIO_MAIN and os.getenv('GATEIO_API_KEY') and os.getenv('GATEIO_API_SECRET'):
        gateio_main_account = GateioClient(GATEIO_MAIN_ACCOUNT_CONFIG.copy())
        accounts.append(gateio_main_account)
        print(f"已启用 {GATEIO_MAIN_ACCOUNT_CONFIG['name']}")
    
    if ENABLE_GATEIO_SUB and os.getenv('GATEIO_SUB_API_KEY') and os.getenv('GATEIO_SUB_API_SECRET'):
        gateio_sub_account = GateioClient(GATEIO_SUB_ACCOUNT_CONFIG.copy())
        accounts.append(gateio_sub_account)
        print(f"已启用 {GATEIO_SUB_ACCOUNT_CONFIG['name']}")
    
    # 检查是否有至少一个账户启用
    if not accounts:
        print("错误: 没有启用任何账户，请至少启用一个账户")
        return
    
    # 初始化通知服务
    notification_type = os.getenv('NOTIFICATION_TYPE')
    if notification_type == 'TELEGRAM':
        notifier = TelegramService()
    else:
        notifier = FeishuNotifier()

    # 创建调度器
    scheduler = TaskScheduler()

    def check_positions():
        """检查所有账户的仓位变化并发送通知"""
        for account in accounts:
            try:
                changes = account.check_position_changes()
                if changes['new_positions'] or changes['closed_positions']:
                    message = notifier.format_position_message(changes, account.exchange)
                    notifier.send_message(message)
            except Exception as e:
                print(f"{account.account_name} 检查仓位失败: {str(e)}")

    def send_daily_report():
        """发送所有账户的每日报告"""
        try:
            # 收集所有账户的信息
            all_balances = []
            all_positions = []
            
            for account in accounts:
                try:
                    balance = account.get_account_balance()
                    positions = account.get_positions()
                    all_balances.append(balance)
                    all_positions.extend(positions)
                except Exception as e:
                    print(f"{account.account_name} 获取数据失败: {str(e)}")
            
            # 格式化并发送报告
            if all_balances:
                message = notifier.format_daily_report(all_balances, all_positions)
                notifier.send_message(message)
            else:
                print("发送每日报告失败: 没有获取到任何账户数据")
        except Exception as e:
            print(f"发送每日报告失败: {str(e)}")

    async def run_telegram_handler():
        """运行Telegram消息处理器"""
        if notification_type == 'TELEGRAM':
            await notifier.start_message_handler(accounts)

    def start_telegram_handler():
        """在新线程中启动Telegram处理器"""
        if notification_type == 'TELEGRAM':
            def run_async_handler():
                asyncio.run(run_telegram_handler())
            
            telegram_thread = threading.Thread(target=run_async_handler, daemon=True)
            telegram_thread.start()

    # 添加定时任务
    scheduler.add_interval_task(NOTIFY_INTERVAL, check_positions)
    scheduler.add_daily_task(DAILY_REPORT_TIME, send_daily_report)

    # 启动时先执行一次每日报告
    send_daily_report()

    # 如果使用Telegram，启动消息处理器
    if notification_type == 'TELEGRAM':
        # 先发送一条带按钮的消息
        notifier.send_buttons()
        
        # 然后启动消息处理器
        start_telegram_handler()

    print(f"监控程序已启动...")
    print(f"- 仓位监控间隔: {NOTIFY_INTERVAL}秒")
    print(f"- 每日报告时间: {DAILY_REPORT_TIME}")
    print(f"- 通知方式: {notification_type}")
    print(f"- 监控交易所账户: {[account.account_name for account in accounts]}")
    print("按 Ctrl+C 可安全退出程序")

    # 运行调度器
    scheduler.run()

if __name__ == "__main__":
    main() 