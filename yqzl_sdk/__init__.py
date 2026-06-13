# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 Python SDK
=====================================

提供对云启智联 AI 文档解析服务的 Python 封装，支持银行回单解析、
银行对账单解析、发票解析、通用文件解析及异步结果查询。

基本用法::

    from yqzl_sdk import YunQiZhiLian

    client = YunQiZhiLian(api_key="as-xxxxxxxxxxxx")
    resp = client.parse_bank_receipt(file="receipt.pdf")
    result = client.wait_for_result(resp.task_id)
"""

__version__ = "1.0.0"
__author__ = "云启智联"

from .client import YunQiZhiLian
from .exceptions import (
    APIError,
    AuthenticationError,
    RateLimitError,
    TaskPendingError,
    YunQiZhiLianError,
)
from .models import PageData, ParseResult, ReceiptData, TaskResponse

__all__ = [
    # 客户端
    "YunQiZhiLian",
    # 异常
    "YunQiZhiLianError",
    "AuthenticationError",
    "TaskPendingError",
    "APIError",
    "RateLimitError",
    # 数据模型
    "TaskResponse",
    "ParseResult",
    "PageData",
    "ReceiptData",
]
