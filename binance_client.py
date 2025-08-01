import ccxt
from typing import Dict, List
from datetime import datetime
import pytz
import logging

logger = logging.getLogger(__name__)

class BinanceClient:
    def __init__(self, config: dict):
        self.account_name = config.pop('name')  # 获取并移除name字段
        self.exchange = ccxt.binance(config)
        self._last_positions = {}
        self._position_open_times = {}

    def get_account_balance(self) -> Dict:
        """获取账户总资产和盈亏信息"""
        try:
            # 获取账户总资产、可用余额和占用保证金
            balance = self.exchange.fetch_balance()
            
            # 尝试获取USDT余额，如果不存在则尝试USDC
            total_balance = 0
            free_balance = 0
            used_balance = 0
            quote_currency = 'USDT'
            
            if 'USDT' in balance['total'] and balance['total']['USDT'] > 0:
                total_balance = balance['total']['USDT']
                free_balance = balance['free'].get('USDT', 0)
                used_balance = balance['used'].get('USDT', 0)
                quote_currency = 'USDT'
            elif 'USDC' in balance['total'] and balance['total']['USDC'] > 0:
                total_balance = balance['total']['USDC']
                free_balance = balance['free'].get('USDC', 0)
                used_balance = balance['used'].get('USDC', 0)
                quote_currency = 'USDC'
            else:
                # 如果都没有，尝试获取USDT（可能为0）
                total_balance = balance['total'].get('USDT', 0)
                free_balance = balance['free'].get('USDT', 0)
                used_balance = balance['used'].get('USDT', 0)
                quote_currency = 'USDT'

            # 获取总未实现盈亏
            account_info = self.exchange.fapiPrivateV2GetAccount()
            total_unrealized_pnl = float(account_info['totalUnrealizedProfit'])

            return {
                'account_name': self.account_name,
                'total_balance': total_balance,
                'free_balance': free_balance,
                'used_balance': used_balance,
                'total_unrealized_pnl': total_unrealized_pnl,
                'quote_currency': quote_currency
            }
        except Exception as e:
            raise Exception(f"{self.account_name} 获取账户余额失败: {str(e)}")

    def get_positions(self) -> List[Dict]:
        """获取当前持仓信息"""
        try:
            positions = self.exchange.fetch_positions()
            active_positions = []
            
            # 设置美国东部时区
            eastern = pytz.timezone('America/New_York')
            
            for position in positions:
                if float(position['contracts']) > 0:
                    # 提取基础货币名称和计价货币（例如从"BTC/USDT:USDT"提取"BTC"和"USDT"）
                    symbol_parts = position['symbol'].split('/')
                    base_currency = symbol_parts[0]
                    
                    # 确定计价货币（USDT或USDC）
                    quote_currency = 'USDT'  # 默认
                    if len(symbol_parts) > 1:
                        quote_part = symbol_parts[1]
                        if ':USDC' in quote_part:
                            quote_currency = 'USDC'
                        elif ':USDT' in quote_part:
                            quote_currency = 'USDT'
                        else:
                            # 尝试从quote_part中提取
                            if 'USDC' in quote_part:
                                quote_currency = 'USDC'
                            elif 'USDT' in quote_part:
                                quote_currency = 'USDT'
                    
                    timestamp = self.exchange.milliseconds()
                    # 转换为美国东部时间
                    utc_dt = datetime.fromtimestamp(timestamp/1000, pytz.UTC)
                    eastern_dt = utc_dt.astimezone(eastern)
                    datetime_str = eastern_dt.strftime('%Y-%m-%d %H:%M:%S')
                    
                    # 计算 percentage 如果它是 None
                    percentage_value = position.get('percentage')
                    if percentage_value is None:
                        # 如果 percentage 为 None，则尝试计算
                        if float(position['initialMargin']) != 0:
                            percentage_value = float(position['unrealizedPnl']) / float(position['initialMargin']) * 100
                        else:
                            percentage_value = 0
                    
                    position_data = {
                        'account_name': self.account_name,
                        'symbol': position['symbol'],
                        'base_currency': base_currency,  # 添加基础货币字段
                        'quote_currency': quote_currency,  # 添加计价货币字段
                        'side': position['side'],
                        'contracts': position['contracts'],
                        'entryPrice': position['entryPrice'],
                        'margin': position['initialMargin'],
                        'unrealizedPnl': position['unrealizedPnl'],
                        'percentage': percentage_value,
                        'timestamp': timestamp,
                        'datetime': datetime_str
                    }
                    active_positions.append(position_data)
            return active_positions
        except Exception as e:
            raise Exception(f"{self.account_name} 获取持仓信息失败: {str(e)}")

    def check_position_changes(self) -> Dict:
        """检查仓位变化"""
        current_positions = {
            p['symbol']: p for p in self.get_positions()
        }
        
        changes = {
            'new_positions': [],
            'closed_positions': [],
            'modified_positions': []
        }

        # 检查新开仓和仓位修改
        for symbol, position in current_positions.items():
            if symbol not in self._last_positions:
                changes['new_positions'].append(position)
                # 记录开仓时间
                self._position_open_times[symbol] = position['datetime']
            elif position != self._last_positions[symbol]:
                changes['modified_positions'].append({
                    'old': self._last_positions[symbol],
                    'new': position
                })

        # 检查平仓
        for symbol, position in self._last_positions.items():
            if symbol not in current_positions:
                # 添加开仓时间到平仓信息中
                position['open_time'] = self._position_open_times.get(symbol)
                changes['closed_positions'].append(position)
                # 清除开仓时间记录
                self._position_open_times.pop(symbol, None)

        self._last_positions = current_positions
        return changes 

    async def get_account_overview(self) -> str:
        """Get account overview including main and sub-accounts"""
        try:
            # 获取主账户资产
            main_account = await self.client.futures_account()
            total_wallet_balance = float(main_account['totalWalletBalance'])
            total_unrealized_profit = float(main_account['totalUnrealizedProfit'])
            
            message = "📊 账户资产概览\n\n"
            message += "主账户:\n"
            message += f"💰 钱包余额: {total_wallet_balance:.2f} USDT\n"
            message += f"📈 未实现盈亏: {total_unrealized_profit:.2f} USDT\n"
            message += f"🏦 总资产: {(total_wallet_balance + total_unrealized_profit):.2f} USDT\n\n"

            # 获取子账户资产（如果有的话）
            try:
                sub_accounts = await self.client.futures_sub_account_list()
                if sub_accounts:
                    message += "子账户:\n"
                    for account in sub_accounts:
                        email = account['email']
                        balance = float(account['totalWalletBalance'])
                        unrealized = float(account.get('totalUnrealizedProfit', 0))
                        message += f"📧 {email}\n"
                        message += f"💰 钱包余额: {balance:.2f} USDT\n"
                        message += f"📈 未实现盈亏: {unrealized:.2f} USDT\n"
                        message += f"🏦 总资产: {(balance + unrealized):.2f} USDT\n\n"
            except:
                pass  # 如果没有子账户或没有权限，就跳过

            return message
        except Exception as e:
            logger.error(f"Error getting account overview: {e}")
            return "获取账户概览失败"