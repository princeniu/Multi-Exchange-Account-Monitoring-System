# 多交易所账户监控系统

<p align="center">
  <a href="./README.md">English</a> | 
  <a href="#readme">简体中文</a>
</p>

该项目用于监控多个加密货币交易所（包括币安、Bybit和Gate.io）的仓位变化和资产情况。系统支持主账户和子账户，并通过飞书或 Telegram 进行通知。系统会实时监控账户仓位变化，在发生开仓、平仓等操作时立即通知，并在每天固定时间发送账户总资产报告。

## 功能特性

- **多交易所支持**：支持币安、Bybit和Gate.io交易所
- **多账户监控**：支持主账户和子账户同时监控
- **实时仓位监控**：实时监控合约账户仓位变化
- **自动仓位检测**：自动识别开仓和平仓操作
- **每日定时报告**：每日定时发送账户总资产报告
- **报告自动存储**：自动将每日报告存储到本地
- **多通知渠道**：支持飞书和Telegram通知
- **Telegram交互功能**：支持Telegram查询功能和命令交互
- **自定义监控**：支持自定义监控间隔和报告时间
- **错误处理**：异常自动重试和错误通知
- **持仓时长统计**：跟踪并显示持仓时长
- **盈亏计算**：计算并显示盈亏和收益率
- **排序持仓展示**：按盈亏排序的持仓展示
- **多账户资产汇总**：提供跨所有账户的综合资产统计
- **时区支持**：所有时间显示均采用美东时间（ET），自动处理夏令时转换

## 支持的交易所

### 币安
- 主账户和子账户支持
- 实时仓位监控
- 全面的余额和盈亏跟踪

### Bybit
- 主账户和子账户支持
- 仓位变化检测
- 资产余额监控

### Gate.io
- 主账户和子账户支持
- 合约交易监控
- 实时仓位跟踪

## 通知功能详解

### 仓位变化通知

- **新开仓通知**：

  - 账户类型（主账户/子账户）
  - 币种和交易对
  - 开仓方向（做多/做空）
  - 开仓价格
  - 开仓数量
  - 使用保证金
  - 开仓时间（美东时间）

- **平仓通知**：
  - 账户类型（主账户/子账户）
  - 币种和交易对
  - 持仓方向
  - 开仓价格和平仓价格
  - 持仓数量
  - 盈亏金额和收益率
  - 持仓时长（天/小时/分钟）
  - 平仓时间（美东时间）

### 每日账户报告

- **账户概览**：
  - 各账户总资产（USDT/USDC）
  - 账户组合总资产
  - 各账户可用余额
  - 各账户占用保证金
  - 各账户未实现盈亏
- **持仓明细**（按账户和盈亏排序）：
  - 账户类型
  - 交易对
  - 持仓方向
  - 未实现盈亏
  - 收益率百分比

## 安装要求

- Python 3.8+
- ccxt >= 2.0.0
- requests >= 2.26.0
- schedule >= 1.1.0
- python-dotenv >= 0.19.0
- pytz >= 2021.1
- python-telegram-bot==20.8

## 安装步骤

### 方法一：直接部署

如果部署在服务器：

```bash
# 下载 miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh

# 添加执行权限
chmod +x Miniconda3-latest-Linux-x86_64.sh

# 安装 miniconda
./Miniconda3-latest-Linux-x86_64.sh

# 更新 bashrc
source ~/.bashrc

# 安装 screen（如果未安装）
yum install screen -y

# 创建 screen 会话
screen -S exchange_monitor

# 退出 screen 会话
# ctrl + a + d

# 重连会话
screen -r exchange_monitor
```

1. 克隆项目到本地
2. 创建虚拟环境

```bash
conda create -n exchange_monitor
conda activate exchange_monitor
conda install pip

# 查看环境
# conda env list

# 退出环境
# conda deactivate

# 删除环境
# conda env remove -n exchange_monitor
```

3. 安装依赖：

```bash
pip install -r requirements.txt
```

4. 配置环境变量：
   - 复制 `env.example` 为 `.env`
   - 填入以下配置：

#### 交易所API密钥
```bash
# 币安API配置
BINANCE_API_KEY=your_binance_main_api_key
BINANCE_API_SECRET=your_binance_main_api_secret
SUB_ACCOUNT_API_KEY=your_binance_sub_api_key
SUB_ACCOUNT_API_SECRET=your_binance_sub_api_secret

# Bybit API配置
BYBIT_API_KEY=your_bybit_main_api_key
BYBIT_API_SECRET=your_bybit_main_api_secret
BYBIT_SUB_API_KEY=your_bybit_sub_api_key
BYBIT_SUB_API_SECRET=your_bybit_sub_api_secret

# Gate.io API配置
GATEIO_API_KEY=your_gateio_main_api_key
GATEIO_API_SECRET=your_gateio_main_api_secret
GATEIO_SUB_API_KEY=your_gateio_sub_api_key
GATEIO_SUB_API_SECRET=your_gateio_sub_api_secret
```

#### 账户启用配置
```bash
# 启用/禁用账户（true/false）
ENABLE_BINANCE_MAIN=true
ENABLE_BINANCE_SUB=true
ENABLE_BYBIT_MAIN=true
ENABLE_BYBIT_SUB=false
ENABLE_GATEIO_MAIN=true
ENABLE_GATEIO_SUB=false
```

#### 通知配置
```bash
# 通知设置
NOTIFICATION_TYPE=TELEGRAM  # 或 FEISHU
NOTIFY_INTERVAL=30  # 监控间隔（秒）
DAILY_REPORT_TIME=09:00  # 每日报告时间（HH:MM）

# 飞书配置
FEISHU_WEBHOOK_URL=your_feishu_webhook_url

# Telegram配置
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

### 方法二：Docker部署

1. 克隆项目到本地
2. 配置环境变量：
   - 复制 `env.example` 为 `.env` 并填入相关配置（与上述直接部署相同）
3. 使用docker-compose构建并启动容器：

```bash
# 构建并后台启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 重启服务
docker-compose restart
```

## 使用方法

1. 确保配置正确后，运行主程序：

```bash
python main.py
```

2. 程序启动后会：
   - 立即发送一次账户报告
   - 按照设定的间隔监控仓位变化
   - 在每天指定时间发送日报

## 通知服务

系统支持多种通知渠道：

### 飞书通知

- 通过飞书机器人 Webhook 发送通知
- 支持富文本格式
- 实时仓位变动通知
- 每日账户报告

### Telegram 通知

- 通过 Telegram Bot 发送通知
- 支持实时查询功能
- 支持命令交互
- 支持带按钮的消息格式化
- 交互式账户概览和仓位查询

配置方式：

1. 用户需要在 .env 文件中配置：

   - TELEGRAM_BOT_TOKEN：从 @BotFather 获取的机器人 token
   - TELEGRAM_CHAT_ID：目标聊天 ID
   - NOTIFICATION_TYPE：选择 'FEISHU' 或 'TELEGRAM'

2. 当配置为 TELEGRAM 时：

   - 所有通知将通过 Telegram 机器人发送
   - 交互式按钮用于账户查询
   - 基于命令的实时数据交互

## 系统特性

### 多交易所支持

- **币安**：完整的期货交易支持，全面的仓位跟踪
- **Bybit**：完整的仓位监控，余额和盈亏跟踪
- **Gate.io**：合约交易监控，实时仓位更新

### 时区处理

- 所有时间显示均采用美东时间（ET）
- 自动处理夏令时转换

### 错误处理机制

- API 调用失败自动重试
- 网络异常自动重连
- 关键错误日志记录
- 异常情况实时通知
- 调度器异常自动恢复

### 性能优化

- 使用 ccxt 库确保 API 调用限频
- 合理的监控间隔设置
- 高效的数据结构存储历史仓位
- 多账户并发监控优化

### 连接监控功能

- 自动检测系统连接状态
- 断联时立即发送通知
- 自动重连机制
- 重连成功后发送恢复通知
- 多次重连失败发送警告
- 可配置重连间隔和最大重试次数

### 报告存储

- 每日报告自动保存到本地目录
- 历史报告访问
- 结构化报告格式，便于分析

## 文件结构

```
├── main.py                 # 主应用程序入口点
├── config.py              # 配置管理
├── scheduler.py           # 任务调度系统
├── binance_client.py     # 币安交易所客户端
├── bybit_client.py       # Bybit交易所客户端
├── gateio_client.py      # Gate.io交易所客户端
├── services/
│   ├── feishu_service.py    # 飞书通知服务
│   └── telegram_service.py  # Telegram通知服务
├── 每日报告/              # 每日报告存储
├── requirements.txt       # Python依赖
├── docker-compose.yml    # Docker部署配置
├── Dockerfile           # Docker镜像定义
└── README文件           # 文档
```

## 开发计划

### 近期计划

- [ ] 支持更多子账户监控
- [ ] 添加图表展示功能
- [ ] 支持自定义通知模板
- [ ] 添加账户组合分析功能
- [ ] 添加更多通知渠道（如企业微信、Discord 等）
- [ ] 基于Web的管理界面
- [ ] 增强的错误报告和监控

### 待优化项目

- [ ] 添加单元测试
- [ ] 优化错误重试机制
- [ ] 增加数据持久化存储
- [ ] 优化多账户并发监控
- [ ] 添加性能指标和监控
- [ ] 实现速率限制和API配额管理

## 许可证

MIT License
