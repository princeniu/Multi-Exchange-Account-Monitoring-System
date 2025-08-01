from telegram import Bot, Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError, BadRequest
import telegram
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import asyncio
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class TelegramService:
    def __init__(self):
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self._bot = None
        self._loop = None
        self._application = None

        # 创建报告保存目录
        self.report_dir = os.path.join(os.path.dirname(__file__), '..', '每日报告')
        if not os.path.exists(self.report_dir):
            os.makedirs(self.report_dir)

    @property
    def bot(self):
        """延迟初始化 bot，确保在正确的事件循环中创建"""
        if self._bot is None:
            self._bot = Bot(token=self.bot_token)
        return self._bot
    
    @property
    def application(self):
        """获取应用程序实例"""
        if self._application is None:
            self._application = Application.builder().token(self.bot_token).build()
        return self._application

    def send_message(self, message: str):
        """同步发送消息方法"""
        try:
            # 创建新的事件循环
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # 在新的事件循环中创建新的 bot 实例
            temp_bot = Bot(token=self.bot_token)
            
            # 发送消息
            loop.run_until_complete(self._async_send_message(temp_bot, message))
            
            # 关闭事件循环
            loop.close()
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")

    async def _async_send_message(self, bot, message: str):
        """异步发送消息方法"""
        try:
            await bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
        except TelegramError as e:
            logger.error(f"Failed to send Telegram message: {e}")
    
    async def send_message_with_buttons(self):
        """发送带按钮的消息"""
        try:
            # 尝试创建内联键盘
            keyboard = [
                [InlineKeyboardButton("查询账户", callback_data="query_account")],
                [InlineKeyboardButton("查询持仓", callback_data="query_positions")],
                [InlineKeyboardButton("日报", callback_data="daily_report")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # 发送带按钮的消息
            message = await self.bot.send_message(
                chat_id=self.chat_id,
                text="请选择要执行的操作：",
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
            logger.info(f"已发送带按钮的消息到聊天ID: {self.chat_id}, 消息ID: {message.message_id}")
            
            # 验证是否成功发送按钮
            if not message.reply_markup:
                logger.warning("消息发送成功但没有按钮，尝试发送备用指令消息")
                await self.send_command_instructions()
                
        except TelegramError as e:
            logger.error(f"Failed to send message with buttons: {e}")
            # 尝试发送普通文本消息，告知用户如何操作
            await self.send_command_instructions()
            
    async def send_command_instructions(self):
        """发送命令使用说明"""
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text="无法显示按钮菜单。请使用以下命令：\n\n"
                     "/start - 显示主菜单\n"
                     "/query_account - 查询账户\n"
                     "/query_positions - 查询持仓\n"
                     "/daily_report - 日报"
            )
            logger.info("已发送命令使用说明")
        except Exception as text_error:
            logger.error(f"发送命令使用说明失败: {text_error}")
            
    def send_buttons(self):
        """同步方法发送按钮菜单"""
        try:
            # 创建新的事件循环
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # 在新的事件循环中创建新的 bot 实例
            temp_bot = Bot(token=self.bot_token)
            
            # 发送带按钮的消息
            keyboard = [
                [InlineKeyboardButton("查询账户", callback_data="query_account")],
                [InlineKeyboardButton("查询持仓", callback_data="query_positions")],
                [InlineKeyboardButton("日报", callback_data="daily_report")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            async def send():
                result = await temp_bot.send_message(
                    chat_id=self.chat_id,
                    text="请选择要执行的操作：",
                    reply_markup=reply_markup,
                    parse_mode='HTML'
                )
                return result
            
            result = loop.run_until_complete(send())
            
            # 验证按钮是否发送成功
            if not result.reply_markup:
                print("消息发送成功但没有按钮，尝试发送备用指令消息")
                
                async def send_instructions():
                    await temp_bot.send_message(
                        chat_id=self.chat_id,
                        text="无法显示按钮菜单。请使用以下命令：\n\n"
                             "/start - 显示主菜单\n"
                             "/query_account - 查询账户\n"
                             "/query_positions - 查询持仓\n"
                             "/daily_report - 日报"
                    )
                
                loop.run_until_complete(send_instructions())
            
            # 关闭事件循环
            loop.close()
            print(f"已发送Telegram按钮菜单到聊天ID: {self.chat_id}")
            print(f"消息ID: {result.message_id}, 是否有键盘: {bool(result.reply_markup)}")
            
        except Exception as e:
            logger.error(f"Failed to send buttons: {e}")
            print(f"发送Telegram按钮菜单失败: {e}")
            # 尝试发送普通文本消息
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                async def send_text():
                    await temp_bot.send_message(
                        chat_id=self.chat_id,
                        text="无法显示按钮菜单。请使用以下命令：\n\n"
                             "/start - 显示主菜单\n"
                             "/query_account - 查询账户\n"
                             "/query_positions - 查询持仓\n"
                             "/daily_report - 日报"
                    )
                
                loop.run_until_complete(send_text())
                loop.close()
                print("已发送备用文本消息指令")
            except Exception as text_error:
                print(f"发送备用文本消息也失败: {text_error}")
    
    async def handle_button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, accounts):
        """处理按钮回调查询"""
        query = update.callback_query
        chat_id = query.message.chat_id
        
        try:
            # 不尝试应答回调查询，直接处理请求
            # 这样可以避免"Query is too old"错误
            callback_data = query.data
            logger.info(f"收到按钮回调: {callback_data}")
            
            if callback_data == "query_account":
                # 收集所有账户的信息（仅余额部分）
                all_balances = []
                for account in accounts:
                    balance = account.get_account_balance()
                    all_balances.append(balance)
                
                # 计算总资产和总未实现盈亏
                total_balance = sum(balance['total_balance'] for balance in all_balances)
                total_unrealized_pnl = sum(balance['total_unrealized_pnl'] for balance in all_balances)
                
                # 格式化消息
                message = "📊 账户资产概览\n\n"
                
                # 总览部分
                message += f"💰 总资产: {total_balance:.2f} USDT\n"
                message += f"📈 未实现盈亏: {total_unrealized_pnl:.2f} USDT\n\n"
                
                # 各账户详细信息
                for balance in all_balances:
                    message += f"【{balance['account_name']}】\n"
                    message += f"💰 总资产: {balance['total_balance']:.2f} USDT\n"
                    message += f"💵 可用余额: {balance['free_balance']:.2f} USDT\n"
                    message += f"🔒 占用保证金: {balance['used_balance']:.2f} USDT\n"
                    message += f"📈 未实现盈亏: {balance['total_unrealized_pnl']:.2f} USDT\n\n"
                
                # 不再尝试编辑原消息，直接发送新消息
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode='HTML'
                )
                
            elif callback_data == "query_positions":
                # 收集所有账户的持仓信息
                positions = []
                for account in accounts:
                    try:
                        account_positions = account.get_positions()
                        positions.extend(account_positions)
                    except Exception as e:
                        logger.error(f"{account.account_name} 检查仓位失败: {e}")
                        await self.bot.send_message(
                            chat_id=chat_id,
                            text=f"{account.account_name} 检查仓位失败: {str(e)[:100]}..."
                        )
                
                if positions:
                    # 将持仓按账户名称分组
                    account_positions = {}
                    
                    for pos in positions:
                        account_name = pos['account_name']
                        if account_name not in account_positions:
                            account_positions[account_name] = []
                        account_positions[account_name].append(pos)
                    
                    # 格式化消息
                    message = "📍 当前持仓信息\n\n"
                    
                    # 对每个账户的持仓按未实现盈亏排序并显示
                    for account_name, pos_list in account_positions.items():
                        # 安全地进行排序
                        try:
                            pos_list.sort(key=lambda x: float(x.get('unrealizedPnl', 0) or 0), reverse=True)
                        except Exception as e:
                            logger.error(f"排序持仓失败: {e}")
                        
                        message += f"📍 {account_name}持仓:\n\n"
                        for pos in pos_list:
                            # 确保所有数值都有默认值以防None
                            unrealized_pnl = 0 if pos.get('unrealizedPnl') is None else float(pos['unrealizedPnl'])
                            percentage = 0 if pos.get('percentage') is None else float(pos['percentage'])
                            
                            message += f"{pos['base_currency']} "
                            message += f"{pos['side']} "
                            message += f"{unrealized_pnl:.2f} USDT ({percentage:.2f}%)\n\n"
                else:
                    message = "📍 当前无持仓\n\n"
                
                # 直接发送新消息
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode='HTML'
                )
                
            elif callback_data == "daily_report":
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
                        logger.error(f"{account.account_name} 获取数据失败: {e}")
                
                # 格式化报告
                message = self.format_daily_report(all_balances, all_positions)
                
                # 直接发送新消息
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode='HTML'
                )
            
            # 发送新的按钮菜单
            await self.send_message_with_buttons()
            
        except Exception as e:
            logger.error(f"处理按钮回调时出错: {e}")
            try:
                error_message = f"处理请求时出错，请重试或使用命令: {str(e)[:100]}..."
                await self.bot.send_message(chat_id=chat_id, text=error_message)
                await self.send_message_with_buttons()
            except Exception as send_error:
                logger.error(f"发送错误消息失败: {send_error}")

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """处理 /start 命令"""
        await self.send_message_with_buttons()

    async def query_account_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """处理 /query_account 命令"""
        try:
            # 从上下文中获取账户列表
            accounts = getattr(context.application, 'accounts', [])
            if not accounts:
                await update.message.reply_text("未找到账户信息，请稍后重试")
                return
                
            # 收集所有账户的信息
            all_balances = []
            for account in accounts:
                balance = account.get_account_balance()
                all_balances.append(balance)
            
            # 计算总资产和总未实现盈亏
            total_balance = sum(balance['total_balance'] for balance in all_balances)
            total_unrealized_pnl = sum(balance['total_unrealized_pnl'] for balance in all_balances)
            
            # 格式化消息
            message = "📊 账户资产概览\n\n"
            
            # 总览部分
            message += f"💰 总资产: {total_balance:.2f} USDT\n"
            message += f"📈 未实现盈亏: {total_unrealized_pnl:.2f} USDT\n\n"
            
            # 各账户详细信息
            for balance in all_balances:
                message += f"【{balance['account_name']}】\n"
                message += f"💰 总资产: {balance['total_balance']:.2f} USDT\n"
                message += f"💵 可用余额: {balance['free_balance']:.2f} USDT\n"
                message += f"🔒 占用保证金: {balance['used_balance']:.2f} USDT\n"
                message += f"📈 未实现盈亏: {balance['total_unrealized_pnl']:.2f} USDT\n\n"
            
            await update.message.reply_text(message, parse_mode='HTML')
        except Exception as e:
            logger.error(f"查询账户命令处理出错: {e}")
            await update.message.reply_text(f"处理命令时出错: {str(e)[:100]}...")
            
    async def query_positions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """处理 /query_positions 命令"""
        try:
            # 从上下文中获取账户列表
            accounts = getattr(context.application, 'accounts', [])
            if not accounts:
                await update.message.reply_text("未找到账户信息，请稍后重试")
                return
                
            # 收集所有账户的持仓信息
            positions = []
            for account in accounts:
                try:
                    account_positions = account.get_positions()
                    positions.extend(account_positions)
                except Exception as e:
                    logger.error(f"{account.account_name} 检查仓位失败: {e}")
                    await update.message.reply_text(f"{account.account_name} 检查仓位失败: {str(e)[:100]}...")
            
            if positions:
                # 将持仓按账户名称分组
                account_positions = {}
                
                for pos in positions:
                    account_name = pos['account_name']
                    if account_name not in account_positions:
                        account_positions[account_name] = []
                    account_positions[account_name].append(pos)
                
                # 格式化消息
                message = "📍 当前持仓信息\n\n"
                
                # 对每个账户的持仓按未实现盈亏排序并显示
                for account_name, pos_list in account_positions.items():
                    # 安全地进行排序
                    try:
                        pos_list.sort(key=lambda x: float(x.get('unrealizedPnl', 0) or 0), reverse=True)
                    except Exception as e:
                        logger.error(f"排序持仓失败: {e}")
                    
                    message += f"📍 {account_name}持仓:\n\n"
                    for pos in pos_list:
                        # 确保所有数值都有默认值以防None
                        unrealized_pnl = 0 if pos.get('unrealizedPnl') is None else float(pos['unrealizedPnl'])
                        percentage = 0 if pos.get('percentage') is None else float(pos['percentage'])
                        
                        message += f"{pos['base_currency']} "
                        message += f"{pos['side']} "
                        message += f"{unrealized_pnl:.2f} USDT ({percentage:.2f}%)\n\n"
            else:
                message = "📍 当前无持仓\n\n"
            
            await update.message.reply_text(message, parse_mode='HTML')
        except Exception as e:
            logger.error(f"查询持仓命令处理出错: {e}")
            await update.message.reply_text(f"处理命令时出错: {str(e)[:100]}...")
            
    async def daily_report_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """处理 /daily_report 命令"""
        try:
            # 从上下文中获取账户列表
            accounts = getattr(context.application, 'accounts', [])
            if not accounts:
                await update.message.reply_text("未找到账户信息，请稍后重试")
                return
                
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
                    logger.error(f"{account.account_name} 获取数据失败: {e}")
            
            # 格式化报告
            message = self.format_daily_report(all_balances, all_positions)
            
            await update.message.reply_text(message, parse_mode='HTML')
        except Exception as e:
            logger.error(f"每日报告命令处理出错: {e}")
            await update.message.reply_text(f"处理命令时出错: {str(e)[:100]}...")
    
    async def test_buttons_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """测试按钮功能的命令"""
        try:
            keyboard = [
                [InlineKeyboardButton("查询账户", callback_data="query_account")],
                [InlineKeyboardButton("查询持仓", callback_data="query_positions")],
                [InlineKeyboardButton("日报", callback_data="daily_report")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "这是一个测试按钮。请点击以下按钮:",
                reply_markup=reply_markup
            )
            logger.info("已发送测试按钮")
        except Exception as e:
            logger.error(f"发送测试按钮失败: {e}")
            await update.message.reply_text(f"发送测试按钮失败: {e}")
    
    async def direct_query_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """直接执行查询的命令，绕过按钮回调"""
        try:
            # 在新版本中，参数可以从context.args直接获取，无需额外配置
            if context.args and len(context.args) > 0:
                action = context.args[0].lower()
                
                # 模拟按钮回调
                callback_data = None
                if action in ["account", "a"]:
                    callback_data = "query_account"
                elif action in ["positions", "position", "p"]:
                    callback_data = "query_positions"
                elif action in ["report", "daily", "r", "d"]:
                    callback_data = "daily_report"
                
                if callback_data:
                    await update.message.reply_text(f"正在执行: {callback_data}...")
                    
                    # 创建一个模拟的回调查询对象
                    class MockCallback:
                        def __init__(self):
                            self.data = callback_data
                            self.message = update.message
                    
                    class MockUpdate:
                        def __init__(self):
                            self.callback_query = MockCallback()
                    
                    mock_update = MockUpdate()
                    
                    # 调用处理回调的方法
                    await self.handle_button_callback(mock_update, context, context.application.accounts)
                    return
            
            # 如果没有有效参数，显示帮助信息
            await update.message.reply_text(
                "使用方法: /query [类型]\n\n"
                "类型可以是:\n"
                "- account 或 a: 查询账户\n"
                "- positions 或 p: 查询持仓\n"
                "- report 或 r: 查询日报\n\n"
                "例如: /query a"
            )
        except Exception as e:
            logger.error(f"直接查询命令出错: {e}")
            await update.message.reply_text(f"执行查询失败: {str(e)[:100]}...")

    async def simple_account_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """查询账户信息的快速命令"""
        try:
            # 显示正在处理消息
            processing_message = await update.message.reply_text("正在查询账户信息，请稍候...")
            
            # 从上下文中获取账户列表
            accounts = getattr(context.application, 'accounts', [])
            if not accounts:
                await update.message.reply_text("未找到账户信息，请稍后重试")
                return
                
            # 收集所有账户的信息
            all_balances = []
            for account in accounts:
                balance = account.get_account_balance()
                all_balances.append(balance)
            
            # 计算总资产和总未实现盈亏
            total_balance = sum(balance['total_balance'] for balance in all_balances)
            total_unrealized_pnl = sum(balance['total_unrealized_pnl'] for balance in all_balances)
            
            # 格式化消息
            message = "📊 账户资产概览\n\n"
            
            # 总览部分
            message += f"💰 总资产: {total_balance:.2f} USDT\n"
            message += f"📈 未实现盈亏: {total_unrealized_pnl:.2f} USDT\n\n"
            
            # 各账户详细信息
            for balance in all_balances:
                message += f"【{balance['account_name']}】\n"
                message += f"💰 总资产: {balance['total_balance']:.2f} USDT\n"
                message += f"💵 可用余额: {balance['free_balance']:.2f} USDT\n"
                message += f"🔒 占用保证金: {balance['used_balance']:.2f} USDT\n"
                message += f"📈 未实现盈亏: {balance['total_unrealized_pnl']:.2f} USDT\n\n"
            
            # 删除处理中消息
            await context.bot.delete_message(chat_id=update.message.chat_id, message_id=processing_message.message_id)
            
            # 发送结果
            await update.message.reply_text(message, parse_mode='HTML')
        except Exception as e:
            logger.error(f"简单查询账户命令处理出错: {e}")
            await update.message.reply_text(f"处理命令时出错: {str(e)[:100]}...")
            
    async def simple_positions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """简化的查询持仓命令 (/p)"""
        try:
            # 发送"正在处理"消息
            processing_message = await update.message.reply_text("正在查询持仓信息...")
            
            # 从上下文中获取账户列表
            accounts = getattr(context.application, 'accounts', [])
            if not accounts:
                await update.message.reply_text("未找到账户信息，请稍后重试")
                return
                
            # 收集所有账户的持仓信息
            positions = []
            for account in accounts:
                try:
                    account_positions = account.get_positions()
                    positions.extend(account_positions)
                except Exception as e:
                    logger.error(f"{account.account_name} 检查仓位失败: {e}")
                    await update.message.reply_text(f"{account.account_name} 检查仓位失败: {str(e)[:100]}...")
            
            if positions:
                # 将持仓按账户名称分组
                account_positions = {}
                
                for pos in positions:
                    account_name = pos['account_name']
                    if account_name not in account_positions:
                        account_positions[account_name] = []
                    account_positions[account_name].append(pos)
                
                # 格式化消息
                message = "📍 当前持仓信息\n\n"
                
                # 对每个账户的持仓按未实现盈亏排序并显示
                for account_name, pos_list in account_positions.items():
                    # 安全地进行排序
                    try:
                        pos_list.sort(key=lambda x: float(x.get('unrealizedPnl', 0) or 0), reverse=True)
                    except Exception as e:
                        logger.error(f"排序持仓失败: {e}")
                    
                    message += f"📍 {account_name}持仓:\n\n"
                    for pos in pos_list:
                        # 确保所有数值都有默认值以防None
                        unrealized_pnl = 0 if pos.get('unrealizedPnl') is None else float(pos['unrealizedPnl'])
                        percentage = 0 if pos.get('percentage') is None else float(pos['percentage'])
                        
                        message += f"{pos['base_currency']} "
                        message += f"{pos['side']} "
                        message += f"{unrealized_pnl:.2f} USDT ({percentage:.2f}%)\n\n"
            else:
                message = "📍 当前无持仓\n\n"
            
            # 删除处理中消息
            await context.bot.delete_message(chat_id=update.message.chat_id, message_id=processing_message.message_id)
            
            # 发送结果
            await update.message.reply_text(message, parse_mode='HTML')
        except Exception as e:
            logger.error(f"简单查询持仓命令处理出错: {e}")
            await update.message.reply_text(f"处理命令时出错: {str(e)[:100]}...")
            
    async def simple_report_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """查询日报的快速命令"""
        try:
            # 显示正在处理消息
            processing_message = await update.message.reply_text("正在生成日报，请稍候...")
            
            # 从上下文中获取账户列表
            accounts = getattr(context.application, 'accounts', [])
            if not accounts:
                await update.message.reply_text("未找到账户信息，请稍后重试")
                return
                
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
                    logger.error(f"{account.account_name} 获取数据失败: {e}")
            
            # 格式化报告
            message = self.format_daily_report(all_balances, all_positions)
            
            # 删除处理中消息
            await context.bot.delete_message(chat_id=update.message.chat_id, message_id=processing_message.message_id)
            
            # 发送结果
            await update.message.reply_text(message, parse_mode='HTML')
        except Exception as e:
            logger.error(f"简单日报命令处理出错: {e}")
            await update.message.reply_text(f"处理命令时出错: {str(e)[:100]}...")

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """显示帮助信息的命令"""
        help_text = (
            "📱 交易所监控机器人使用帮助\n\n"
            "可用命令:\n"
            "/a - 查询账户余额和资产\n"
            "/p - 查询当前持仓\n"
            "/r - 生成每日报告\n"
            "/start - 显示主菜单\n"
            "/test - 测试按钮功能\n"
            "/help - 显示此帮助信息\n\n"
            "如果您看不到按钮，请使用上述命令来操作。"
        )
        await update.message.reply_text(help_text)

    async def start_message_handler(self, accounts):
        """启动消息处理器"""
        try:
            # 将账户列表存储到应用程序上下文中
            self.application.accounts = accounts
            
            # 设置处理器
            self.application.add_handler(CommandHandler("start", self.start_command))
            self.application.add_handler(CommandHandler("query_account", self.query_account_command))
            self.application.add_handler(CommandHandler("query_positions", self.query_positions_command))
            self.application.add_handler(CommandHandler("daily_report", self.daily_report_command))
            
            # 添加测试命令
            self.application.add_handler(CommandHandler("test_buttons", self.test_buttons_command))
            self.application.add_handler(CommandHandler("test", self.test_buttons_command))  # 别名
            self.application.add_handler(CommandHandler("query", self.direct_query_command))
            
            # 添加简化快捷命令
            self.application.add_handler(CommandHandler("a", self.simple_account_command))
            self.application.add_handler(CommandHandler("p", self.simple_positions_command))
            self.application.add_handler(CommandHandler("r", self.simple_report_command))
            self.application.add_handler(CommandHandler("help", self.help_command))
            
            # 添加回调查询处理器，使用部分应用传递accounts参数
            callback_handler = CallbackQueryHandler(
                lambda update, context: self.handle_button_callback(update, context, accounts)
            )
            self.application.add_handler(callback_handler)
            
            # 启动应用
            await self.application.initialize()
            await self.application.start()
            
            # 配置并启动轮询，添加错误处理
            try:
                await self.application.updater.start_polling(
                    allowed_updates=Update.ALL_TYPES,
                    error_callback=self._polling_error_handler
                )
            except Exception as polling_error:
                logger.error(f"启动轮询时出错: {polling_error}")
            
            # 首次启动时发送按钮菜单
            await self.send_message_with_buttons()
            logger.info("Telegram机器人已启动，并发送了初始按钮菜单")
            
            try:
                # 在python-telegram-bot 20.8版本中直接使用无限循环保持应用运行
                # 替代application.idle()方法
                logger.info("开始无限循环保持Telegram机器人运行")
                while True:
                    await asyncio.sleep(60)  # 每分钟检查一次
            except asyncio.CancelledError:
                logger.info("接收到取消信号，但允许继续运行")
            except Exception as idle_error:
                logger.error(f"保持应用运行时出错: {idle_error}")
            
        except Exception as e:
            logger.error(f"Error in message handler: {e}")
            try:
                # 即使出错，也尝试发送一条带按钮的消息
                await self.send_message_with_buttons()
            except:
                pass
            
            # 继续运行而不中断主程序
            while True:
                try:
                    await asyncio.sleep(3600)
                except asyncio.CancelledError:
                    continue
                except Exception:
                    await asyncio.sleep(60)
    
    def _polling_error_handler(self, error):
        """处理轮询过程中的错误"""
        logger.error(f"轮询过程中出错: {error}")
        # 不会中断轮询

    def save_daily_report_to_file(self, report_content: str, date: str):
        """保存每日报告到文件"""
        try:
            # 确保文件名格式正确
            filename = f"{date}.txt"
            filepath = os.path.join(self.report_dir, filename)
            
            # 写入文件
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report_content)
                
        except Exception as e:
            print(f"保存每日报告失败: {str(e)}")

    def format_daily_report(self, balances: list, positions: list) -> str:
        """Format daily report message"""
        message = f"📊 每日账户报告 ({datetime.now().strftime('%Y-%m-%d')})\n\n"
        
        # 合计所有账户的总资产和未实现盈亏
        total_balance = sum(balance['total_balance'] for balance in balances)
        total_unrealized_pnl = sum(balance['total_unrealized_pnl'] for balance in balances)
        
        # 添加总览信息
        message += f"💰 总资产: {total_balance:.2f} USDT\n"
        message += f"📈 未实现盈亏: {total_unrealized_pnl:.2f} USDT\n\n"
        
        # 添加各个账户的详细信息
        for balance in balances:
            # 为子账户添加特殊标识
            account_icon = "🔹" if "子账户" in balance['account_name'] else "🔸"
            quote_currency = balance.get('quote_currency', 'USDT')
            message += f"{account_icon}【{balance['account_name']}】\n"
            message += f"总资产: {balance['total_balance']:.2f} {quote_currency}\n"
            message += f"可用余额: {balance['free_balance']:.2f} {quote_currency}\n"
            message += f"占用保证金: {balance['used_balance']:.2f} {quote_currency}\n"
            message += f"未实现盈亏: {balance['total_unrealized_pnl']:.2f} {quote_currency}\n\n"
        
        # 保存每日报告到文件
        self.save_daily_report_to_file(message, datetime.now().strftime('%Y-%m-%d'))
        
        # 添加持仓信息
        if positions:
            # 将持仓按账户名称分组
            account_positions = {}
            
            for pos in positions:
                account_name = pos['account_name']
                if account_name not in account_positions:
                    account_positions[account_name] = []
                account_positions[account_name].append(pos)
            
            # 对每个账户的持仓按未实现盈亏排序并显示
            for account_name, pos_list in account_positions.items():
                pos_list.sort(key=lambda x: float(x['unrealizedPnl'] or 0), reverse=True)
                # 为子账户添加特殊标识
                account_icon = "🔹" if "子账户" in account_name else "🔸"
                message += f"{account_icon}📍 {account_name}持仓:\n\n"
                for pos in pos_list:
                    # 确保所有数值都有默认值以防None
                    unrealized_pnl = 0 if pos.get('unrealizedPnl') is None else float(pos['unrealizedPnl'])
                    percentage = 0 if pos.get('percentage') is None else float(pos['percentage'])
                    quote_currency = pos.get('quote_currency', 'USDT')
                    
                    message += f"{pos['base_currency']} "
                    message += f"{pos['side']} "
                    message += f"{unrealized_pnl:.2f} {quote_currency} ({percentage:.2f}%)\n\n"
        else:
            message += "📍 当前无持仓\n\n"
        
        return message

    def format_position_message(self, changes: dict, exchange) -> str:
        """Format position change message"""
        message = ""
        
        # 处理新开仓
        if changes['new_positions']:
            message += "🆕 新开仓:\n\n"
            for pos in changes['new_positions']:
                quote_currency = pos.get('quote_currency', 'USDT')
                message += f"账户: {pos['account_name']}\n"
                message += f"币种: {pos['base_currency']}\n"
                message += f"方向: {pos['side']}\n"
                message += f"数量: {pos['contracts']}\n"
                message += f"开仓价格: {pos['entryPrice']:.4f}\n"
                message += f"保证金: {float(pos['margin'] or 0):.2f} {quote_currency}\n"
                message += f"时间: {pos['datetime']}\n\n"

        # 处理平仓
        if changes['closed_positions']:
            message += "❌ 已平仓:\n\n"
            for pos in changes['closed_positions']:
                try:
                    current_price = exchange.fetch_ticker(pos['symbol'])['last']
                except Exception as e:
                    logger.error(f"获取价格失败: {e}")
                    current_price = 0
                
                # 计算持仓时长
                try:
                    close_time = datetime.strptime(pos['datetime'], '%Y-%m-%d %H:%M:%S')
                    open_time = datetime.strptime(pos.get('open_time', pos['datetime']), '%Y-%m-%d %H:%M:%S')
                    duration_seconds = int((close_time - open_time).total_seconds())
                    
                    days = duration_seconds // 86400
                    hours = (duration_seconds % 86400) // 3600
                    minutes = (duration_seconds % 3600) // 60
                    
                    if days == 0 and hours == 0 and minutes == 0:
                        minutes = 1
                    
                    duration_parts = []
                    if days > 0:
                        duration_parts.append(f"{days}天")
                    if hours > 0:
                        duration_parts.append(f"{hours}小时")
                    if minutes > 0 or not duration_parts:
                        duration_parts.append(f"{minutes}分钟")
                    duration_str = " ".join(duration_parts)
                except Exception as e:
                    logger.error(f"计算持仓时长失败: {e}")
                    duration_str = "未知"
                
                # 确保所有数值都有默认值以防None
                unrealized_pnl = 0 if pos.get('unrealizedPnl') is None else float(pos['unrealizedPnl'])
                percentage = 0 if pos.get('percentage') is None else float(pos['percentage'])
                quote_currency = pos.get('quote_currency', 'USDT')
                
                message += f"账户: {pos['account_name']}\n"
                message += f"币种: {pos['base_currency']}\n"
                message += f"方向: {pos['side']}\n"
                message += f"开仓价格: {float(pos['entryPrice'] or 0):.4f}\n"
                message += f"平仓价格: {float(current_price):.4f}\n"
                message += f"数量: {pos['contracts']}\n"
                message += f"持仓时长: {duration_str}\n"
                message += f"盈亏: {unrealized_pnl:.2f} {quote_currency} ({percentage:.2f}%)\n"
                message += f"时间: {pos['datetime']}\n\n"

        return message if message else "持仓无变化"

    def format_trade_message(self, trade_data: dict) -> str:
        """Format trade notification message"""
        action = "开仓" if trade_data['action'] == 'OPEN' else "平仓"
        message = f"🔔 {action}通知\n\n"
        message += f"币种: {trade_data['base_currency']}\n"
        message += f"方向: {'做多' if trade_data['side'] == 'LONG' else '做空'}\n"
        message += f"数量: {trade_data['contracts']}\n"
        message += f"价格: {trade_data['price']:.4f}\n"
        if 'pnl' in trade_data:
            message += f"盈亏: {float(trade_data['pnl'] or 0):.2f} ({float(trade_data['roe'] or 0):.2f}%)"
        return message 