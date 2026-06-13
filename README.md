# 云启智联 AI 文档解析服务 Python SDK

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

云启智联 AI 文档解析服务的官方 Python SDK，提供对银行回单、银行对账单、发票及通用文件的智能解析能力。

## 功能特性

- **银行回单解析** - 支持单页多张回单自动裁剪识别
- **银行对账单解析** - 结构化提取对账单流水信息
- **发票解析** - 智能识别发票关键字段
- **通用文件解析** - 适用于各类文档的 OCR 识别
- **异步任务轮询** - 内置 `wait_for_result` 自动等待任务完成
- **回调通知** - 支持配置回调 URL，解析完成自动通知
- **完整类型提示** - 全面支持类型检查，IDE 智能补全友好
- **Pythonic 设计** - 遵循 PEP 8 规范，代码简洁易读

## 安装

```bash
pip install yqzl-ai-sdk
```

或从源码安装：

```bash
git clone https://github.com/yunqi-zhilian/yqzl-ai-sdk-python.git
cd yqzl-ai-sdk-python
pip install .
```

## 快速开始

### 前置准备

在开始使用前，您需要获取一个 API Key。请前往 [云启智联体验中心](http://8.135.62.13:5000) 注册并获取。

### 基础用法

```python
from yqzl_sdk import YunQiZhiLian

# 初始化客户端
client = YunQiZhiLian(api_key="as-xxxxxxxxxxxx")

# 提交银行回单解析任务（上传本地文件）
resp = client.parse_bank_receipt(file="path/to/receipt.pdf")
print(f"任务已提交，task_id: {resp.task_id}")

# 轮询等待解析结果
result = client.wait_for_result(resp.task_id)

# 遍历解析数据
for receipt in result.all_receipts():
    print(f"银行: {receipt.bank_name}")
    print(f"日期: {receipt.create_date}")
    print(f"金额: {receipt.amount}")
    print(f"付款方: {receipt.expend_customer}")
    print(f"收款方: {receipt.income_customer}")
    print("---")
```

### 通过 URL 提交解析任务

```python
# 通过文件 URL 提交任务（无需上传文件）
resp = client.parse_invoice(file_url="https://example.com/invoice.jpg")
print(f"任务已提交，task_id: {resp.task_id}")
```

### 银行对账单解析

```python
resp = client.parse_bank_statement(file="statement.pdf")
result = client.wait_for_result(resp.task_id)

for page in result.pages:
    print(f"第 {page.page_index} 页，共 {len(page.page_data)} 条记录")
```

### 发票解析

```python
resp = client.parse_invoice(file="invoice.jpg")
result = client.wait_for_result(resp.task_id)

for item in result.all_page_data():
    print(item)  # 字典格式，包含所有识别字段
```

### 通用文件解析

```python
resp = client.parse_file(file="document.pdf")
result = client.wait_for_result(resp.task_id)
print(result.raw)  # 获取完整原始响应数据
```

### 手动查询任务结果

```python
from yqzl_sdk import TaskPendingError

resp = client.parse_bank_receipt(file="receipt.pdf")
task_id = resp.task_id

# 手动轮询查询
while True:
    try:
        result = client.get_result(task_id)
        print("解析完成！")
        break
    except TaskPendingError:
        print("任务仍在处理中，等待 3 秒后重试...")
        import time
        time.sleep(3)
```

## 高级用法

### 批量处理多个文件

```python
import os
from yqzl_sdk import YunQiZhiLian, TaskPendingError

client = YunQiZhiLian(api_key="as-xxxxxxxxxxxx")

file_dir = "./receipts/"
task_ids = []

# 批量提交任务
for filename in os.listdir(file_dir):
    if filename.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
        filepath = os.path.join(file_dir, filename)
        resp = client.parse_bank_receipt(file=filepath)
        task_ids.append((filename, resp.task_id))
        print(f"[{filename}] 任务已提交: {resp.task_id}")

# 批量获取结果
results = {}
for filename, task_id in task_ids:
    try:
        result = client.wait_for_result(task_id, max_retries=60, interval=3)
        results[filename] = result
        print(f"[{filename}] 解析完成，共 {result.total_pages} 页")
    except Exception as e:
        print(f"[{filename}] 解析失败: {e}")

# 汇总所有数据
all_receipts = []
for filename, result in results.items():
    all_receipts.extend(result.all_receipts())

print(f"\n共解析 {len(all_receipts)} 张回单")
```

### 使用回调通知

```python
# 提交任务时指定回调 URL，解析完成后服务端将主动通知
resp = client.parse_bank_receipt(
    file="receipt.pdf",
    callback_url="https://your-server.com/api/callback/yqzl"
)
print(f"任务已提交: {resp.task_id}")
# 无需轮询，等待回调即可
```

### 使用上下文管理器

```python
with YunQiZhiLian(api_key="as-xxxxxxxxxxxx") as client:
    resp = client.parse_invoice(file="invoice.png")
    result = client.wait_for_result(resp.task_id)
    # 退出 with 块后自动关闭连接
```

### 连通性测试

```python
client = YunQiZhiLian(api_key="as-xxxxxxxxxxxx")

if client.ping():
    print("服务连通正常，API Key 有效")
else:
    print("连通性测试失败，请检查网络或 API Key")
```

### 自定义轮询参数

```python
# 对于大文件或高峰期，可以增加轮询次数和间隔
result = client.wait_for_result(
    task_id="your-task-id",
    max_retries=120,   # 最多轮询 120 次
    interval=5.0,      # 每 5 秒查询一次
)
```

## 错误处理

SDK 提供了完善的异常体系，所有异常均继承自 `YunQiZhiLianError`：

```python
from yqzl_sdk import (
    YunQiZhiLianError,     # 基础异常
    AuthenticationError,   # 认证失败（3017）
    TaskPendingError,      # 任务未完成（3007）
    APIError,              # API 业务错误
    RateLimitError,        # 频率超限（3016）
)

client = YunQiZhiLian(api_key="as-xxxxxxxxxxxx")

try:
    resp = client.parse_bank_receipt(file="receipt.pdf")
    result = client.wait_for_result(resp.task_id)
except AuthenticationError:
    print("API Key 无效或已过期，请检查配置")
except TaskPendingError as e:
    print(f"任务 {e.task_id} 尚未完成")
except RateLimitError:
    print("请求过于频繁，请稍后重试")
except APIError as e:
    print(f"API 错误 [{e.code}]: {e.msg}")
except YunQiZhiLianError as e:
    print(f"SDK 错误: {e.message}")
```

## 错误码参考

| 错误码 | 含义 | 说明 |
|--------|------|------|
| 1000 | 成功 | 请求处理成功 |
| 3001 | 参数错误 | 请求参数缺失或格式不正确 |
| 3005 | 不支持的文件格式 | 仅支持 pdf, png, jpeg, jpg, bmp, gif |
| 3007 | 任务尚未完成 | 异步任务仍在处理中，请稍后查询 |
| 3016 | 请求频率超限 | 触发服务端限流策略，请稍后重试 |
| 3017 | 认证失败 | API Key 无效、缺失或已过期 |
| 3019 | 请求超时 | 服务端处理超时 |

## 支持的文件格式

| 格式 | 扩展名 |
|------|--------|
| PDF | .pdf |
| PNG | .png |
| JPEG | .jpeg, .jpg |
| BMP | .bmp |
| GIF | .gif |

## 计费说明

- **单价**：0.01 元/页
- **结算方式**：按日结算
- **失败不收费**：解析失败的任务不产生费用

## API 参考

### `YunQiZhiLian(api_key, base_url, timeout)`

客户端主类。

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `api_key` | str | (必填) | API 鉴权密钥 |
| `base_url` | str | `http://8.135.62.13:5000` | 服务地址 |
| `timeout` | int | `30` | 请求超时（秒） |

### 解析方法

所有解析方法签名一致：

```python
client.parse_bank_receipt(file=None, file_url=None, callback_url=None)
client.parse_bank_statement(file=None, file_url=None, callback_url=None)
client.parse_invoice(file=None, file_url=None, callback_url=None)
client.parse_file(file=None, file_url=None, callback_url=None)
```

| 参数 | 类型 | 说明 |
|------|------|------|
| `file` | str / Path / file-like | 本地文件路径或文件对象 |
| `file_url` | str | 文件公网 URL |
| `callback_url` | str | 解析完成回调地址（可选） |

返回 `TaskResponse` 对象，包含 `task_id` 属性。

### `client.get_result(task_id)`

查询任务结果，任务未完成时抛出 `TaskPendingError`。

### `client.wait_for_result(task_id, max_retries, interval)`

轮询等待任务完成。

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `task_id` | str | (必填) | 任务 ID |
| `max_retries` | int | `30` | 最大轮询次数 |
| `interval` | float | `2.0` | 轮询间隔（秒） |

### `client.ping()`

连通性测试，返回 `bool`。

## 相关链接

- [API 在线文档](http://8.135.62.13:5000)
- [体验中心](http://8.135.62.13:5000)

## 许可证

本项目基于 MIT 许可证开源。
