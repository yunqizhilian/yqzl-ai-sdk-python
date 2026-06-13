# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 SDK - 异常定义模块

本模块定义了 SDK 中所有可能抛出的自定义异常类型。
"""

from typing import Optional


class YunQiZhiLianError(Exception):
    """云启智联 SDK 基础异常类

    所有 SDK 抛出的异常均继承自此类，便于统一捕获处理。

    Attributes:
        message: 错误描述信息
    """

    def __init__(self, message: str = "云启智联 SDK 发生未知错误"):
        self.message = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r})"


class AuthenticationError(YunQiZhiLianError):
    """认证失败异常

    当 API Key 无效、缺失或已过期时抛出。
    对应服务端错误码: 3017
    """

    def __init__(self, message: str = "认证失败，请检查 API Key 是否正确"):
        super().__init__(message)


class TaskPendingError(YunQiZhiLianError):
    """任务尚未完成异常

    当查询异步任务结果但任务仍在处理中时抛出。
    对应服务端错误码: 3007

    Attributes:
        task_id: 尚未完成的任务 ID
    """

    def __init__(self, task_id: str, message: Optional[str] = None):
        self.task_id = task_id
        msg = message or f"任务 [{task_id}] 尚未完成，请稍后再试"
        super().__init__(msg)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(task_id={self.task_id!r})"


class APIError(YunQiZhiLianError):
    """API 调用错误异常

    当服务端返回非成功的业务错误码时抛出。

    Attributes:
        code: 服务端返回的错误码
        msg: 服务端返回的错误描述
    """

    # 错误码与中文描述的映射
    ERROR_CODE_MAP = {
        3001: "参数错误",
        3005: "不支持的文件格式",
        3007: "任务尚未完成",
        3016: "请求频率超限，请稍后再试",
        3017: "认证失败",
        3019: "请求超时",
    }

    def __init__(self, code: int, msg: str):
        self.code = code
        self.msg = msg
        description = self.ERROR_CODE_MAP.get(code, "")
        if description:
            full_message = f"API 错误 [{code}]: {msg}（{description}）"
        else:
            full_message = f"API 错误 [{code}]: {msg}"
        super().__init__(full_message)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(code={self.code}, msg={self.msg!r})"


class RateLimitError(APIError):
    """请求频率超限异常

    当请求过于频繁触发服务端限流时抛出。
    对应服务端错误码: 3016
    """

    def __init__(self, msg: str = "请求频率超限"):
        super().__init__(code=3016, msg=msg)


class TimeoutError(APIError):
    """请求超时异常

    当服务端处理请求超时时抛出。
    对应服务端错误码: 3019
    """

    def __init__(self, msg: str = "服务端处理超时"):
        super().__init__(code=3019, msg=msg)
