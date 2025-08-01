import ccxt
from typing import Dict, List
from datetime import datetime
import pytz
import logging
import json

logger = logging.getLogger(__name__)

class GateioClient:
    def __init__(self, config: dict):
        self.account_name = config.pop('name')  # 获取并移除name字段
        self.exchange = ccxt.gateio(config)
        self._last_positions = {}
        self._position_open_times = {}

    def get_account_balance(self) -> Dict:
        """获取账户总资产和盈亏信息"""
        try:
            # 设置具体的交易类型为合约交易
            self.exchange.options['defaultType'] = 'swap'
            
            # 初始化余额变量
            total_balance = 0
            free_balance = 0
            used_balance = 0
            total_unrealized_pnl = 0
            
            try:
                # 首先尝试直接使用Gate.io特定的API端点获取账户信息
                logger.info("尝试使用Gate.io特定的API端点获取账户信息")
                
                # 如果CCXT支持Gate.io的fetchBalance参数
                futures_balance = self.exchange.fetch_balance({'type': 'swap'})
                logger.info(f"Gate.io合约账户余额: {json.dumps(futures_balance, ensure_ascii=True)}")
                
                # 处理'USDT'合约余额
                if 'USDT' in futures_balance.get('total', {}):
                    total_balance = futures_balance['total']['USDT']
                    free_balance = futures_balance['free'].get('USDT', 0)
                    used_balance = futures_balance['used'].get('USDT', 0)
                    logger.info(f"从futures_balance直接获取USDT余额: {total_balance}")
                elif 'info' in futures_balance:
                    # 尝试从info中提取
                    info = futures_balance['info']
                    logger.info(f"Gate.io合约账户info信息: {json.dumps(info, ensure_ascii=True)}")
                    
                    # 遍历info中的所有可能字段
                    if isinstance(info, dict):
                        # 如果info是列表，可能需要找到USDT相关的条目
                        if isinstance(info, list):
                            for item in info:
                                if 'currency' in item and item['currency'] == 'USDT':
                                    logger.info(f"找到USDT货币条目: {item}")
                                    total_balance = float(item.get('total', 0))
                                    free_balance = float(item.get('available', 0))
                                    used_balance = float(item.get('locked', 0))
                                    break
                        else:
                            # 查找常见的余额字段名
                            balance_fields = ['total', 'balance', 'available_balance', 'wallet', 'equity', 'total_equity']
                            for field in balance_fields:
                                if field in info and info[field] is not None:
                                    logger.info(f"找到可能的余额字段 {field}: {info[field]}")
                                    if isinstance(info[field], (int, float)):
                                        total_balance = float(info[field])
                                        break
                                    elif isinstance(info[field], dict) and 'USDT' in info[field]:
                                        total_balance = float(info[field]['USDT'])
                                        break
            except Exception as balance_error:
                logger.error(f"获取Gate.io合约账户余额失败: {balance_error}")
                
            # 如果上面的尝试都失败了，尝试使用fetch_balance的不同参数
            if total_balance == 0:
                logger.info("尝试其他方法获取Gate.io账户余额")
                try:
                    # 尝试不同的账户类型
                    for account_type in ['future', 'futures', 'swap', 'contract', 'spot']:
                        try:
                            logger.info(f"尝试账户类型: {account_type}")
                            balance = self.exchange.fetch_balance({'type': account_type})
                            logger.info(f"账户类型 {account_type} 返回: {json.dumps(balance, ensure_ascii=True)[:200]}...")
                            
                            # 检查是否包含USDT余额
                            if 'USDT' in balance.get('total', {}):
                                total_balance = balance['total']['USDT']
                                free_balance = balance['free'].get('USDT', 0)
                                used_balance = balance['used'].get('USDT', 0)
                                logger.info(f"在账户类型 {account_type} 中找到USDT余额: {total_balance}")
                                break
                        except Exception as e:
                            logger.warning(f"获取账户类型 {account_type} 的余额失败: {e}")
                except Exception as multi_error:
                    logger.error(f"尝试多种账户类型获取余额失败: {multi_error}")
            
            # 如果仍然没有余额，尝试直接访问Gate.io的API
            if total_balance == 0:
                logger.info("尝试直接访问Gate.io API")
                try:
                    # 获取合约账户信息
                    response = self.exchange.private_get_futures_usdt_accounts()
                    logger.info(f"Gate.io API直接响应: {json.dumps(response, ensure_ascii=True)}")
                    
                    # 尝试从响应中提取余额
                    if isinstance(response, dict) and 'total' in response:
                        total_balance = float(response['total'])
                        free_balance = float(response.get('available', 0))
                        used_balance = float(response.get('locked', 0))
                        logger.info(f"从API响应中提取余额: {total_balance}")
                except Exception as api_error:
                    logger.error(f"直接访问Gate.io API失败: {api_error}")

            # 获取总未实现盈亏
            try:
                positions = self.exchange.fetch_positions()
                logger.info(f"获取到的持仓信息: {json.dumps(positions[:2], ensure_ascii=True) if positions else '[]'}")
                
                for position in positions:
                    if position.get('contracts', 0) > 0:
                        pnl = position.get('unrealizedPnl')
                        if pnl is not None:
                            total_unrealized_pnl += float(pnl)
                            logger.info(f"持仓 {position.get('symbol', '未知')} 未实现盈亏: {pnl}")
            except Exception as pos_error:
                logger.error(f"获取持仓信息失败: {pos_error}")

            logger.info(f"最终账户余额: 总资产={total_balance}, 可用={free_balance}, 已用={used_balance}, 未实现盈亏={total_unrealized_pnl}")
            return {
                'account_name': self.account_name,
                'total_balance': total_balance,
                'free_balance': free_balance,
                'used_balance': used_balance,
                'total_unrealized_pnl': total_unrealized_pnl
            }
        except Exception as e:
            logger.error(f"{self.account_name} 获取账户余额失败: {str(e)}")
            raise Exception(f"{self.account_name} 获取账户余额失败: {str(e)}")

    def get_positions(self) -> List[Dict]:
        """获取当前持仓信息"""
        try:
            # 设置具体的交易类型为合约交易
            self.exchange.options['defaultType'] = 'swap'
            
            positions = self.exchange.fetch_positions()
            
            # 处理可能的编码问题
            if isinstance(positions, list):
                positions_str = json.dumps(positions, ensure_ascii=True)
                positions = json.loads(positions_str)
            
            active_positions = []
            
            # 设置美国东部时区
            eastern = pytz.timezone('America/New_York')
            
            for position in positions:
                if float(position.get('contracts', 0)) > 0:
                    # 提取基础货币名称（例如从"BTC/USDT:USDT"提取"BTC"）
                    base_currency = position['symbol'].split('/')[0] if '/' in position['symbol'] else position['symbol'].split(':')[0]
                    
                    timestamp = self.exchange.milliseconds()
                    # 转换为美国东部时间
                    utc_dt = datetime.fromtimestamp(timestamp/1000, pytz.UTC)
                    eastern_dt = utc_dt.astimezone(eastern)
                    datetime_str = eastern_dt.strftime('%Y-%m-%d %H:%M:%S')
                    
                    # 确保unrealizedPnl不为None
                    unrealized_pnl = position.get('unrealizedPnl')
                    if unrealized_pnl is None:
                        unrealized_pnl = 0
                    else:
                        unrealized_pnl = float(unrealized_pnl)
                    
                    # 处理保证金值
                    # 首先尝试获取collateral值，这通常是实际的保证金
                    margin = position.get('collateral')
                    if margin is None or float(margin) == 0:
                        # 如果没有collateral，尝试initialMargin
                        margin = position.get('initialMargin')
                        if margin is None or float(margin) == 0:
                            # 如果没有initialMargin，尝试info中的margin或initial_margin
                            info = position.get('info', {})
                            margin = info.get('margin')
                            if margin is None or float(margin) == 0:
                                margin = info.get('initial_margin')
                            
                    # 确保margin是数字
                    if margin is None:
                        margin = 0
                    else:
                        try:
                            margin = float(margin)
                        except (ValueError, TypeError):
                            margin = 0
                    
                    logger.info(f"持仓 {position.get('symbol', '未知')} 保证金原始值: {position.get('collateral')}, info.margin: {position.get('info', {}).get('margin')}, 最终值: {margin}")
                    
                    # 计算百分比
                    if margin <= 0:
                        percentage = 0
                    else:
                        if 'percentage' in position and position['percentage'] is not None:
                            percentage = float(position['percentage'])
                        else:
                            percentage = (unrealized_pnl / margin) * 100
                    
                    position_data = {
                        'account_name': self.account_name,
                        'symbol': position['symbol'],
                        'base_currency': base_currency,  # 添加基础货币字段
                        'side': position['side'],
                        'contracts': position['contracts'],
                        'entryPrice': position['entryPrice'],
                        'margin': margin,
                        'unrealizedPnl': unrealized_pnl,
                        'percentage': percentage,  # 确保这里赋值的是数字而不是None
                        'timestamp': timestamp,
                        'datetime': datetime_str
                    }
                    active_positions.append(position_data)
            return active_positions
        except Exception as e:
            logger.error(f"{self.account_name} 获取持仓信息失败: {str(e)}")
            raise Exception(f"{self.account_name} 获取持仓信息失败: {str(e)}")

    def check_position_changes(self) -> Dict:
        """检查仓位变化"""
        try:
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
        except Exception as e:
            logger.error(f"{self.account_name} 检查仓位变化失败: {str(e)}")
            return {'new_positions': [], 'closed_positions': [], 'modified_positions': []} 