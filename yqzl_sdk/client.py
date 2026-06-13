# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 SDK - 客户端模块

本模块实现了与云启智联 AI 文档解析服务交互的主客户端类，
提供银行回单解析、对账单解析、发票解析、通用文件解析及异步结果查询等功能。
"""

import logging
import time
from pathlib import Path
from typing import IO, Any, Dict, List, Optional, Union

import requests

from .exceptions import (
    APIError,
    AuthenticationError,
    RateLimitError,
    TaskPendingError,
    YunQiZhiLianError,
)
from .models import ParseResult, TaskResponse

logger = logging.getLogger(__name__)

# 合法文件扩展名
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpeg", ".jpg", ".bmp", ".gif"}


class YunQiZhiLian:
    """云启智联 AI 文档解析服务客户端

    提供对云启智联 AI 文档解析服务所有接口的封装调用。
    支持文件上传和 URL 两种方式提交解析任务，并提供同步轮询等待结果功能。

    Attributes:
        api_key: API 鉴权密钥
        base_url: 服务基础 URL
        timeout: HTTP 请求超时时间（秒）

    Example::

        from yqzl_sdk import YunQiZhiLian

        client = YunQiZhiLian(api_key="as-xxxxxxxxxxxx")

        # 提交银行回单解析任务
        resp = client.parse_bank_receipt(file_path="receipt.pdf")
        print(f"任务已提交: {resp.task_id}")

        # 轮询等待结果
        result = client.wait_for_result(resp.task_id)
        for receipt in result.all_receipts():
            print(f"银行: {receipt.bank_name}, 金额: {receipt.amount}")
    """

    # 默认服务地址
    DEFAULT_BASE_URL = "http://8.135.62.13:5000"

    # 接口路径常量
    _PATH_BANK_RECEIPT = "/AIService/bank_receipt_parsing"
    _PATH_BANK_STATEMENT = "/AIService/bank_statement_parsing"
    _PATH_INVOICE = "/AIService/invoice_parsing"
    _PATH_FILE_PARSING = "/AIService/file_parsing"
    _PATH_ASYNC_RESULT = "/AIService/async_result"

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = 30,
    ) -> None:
        """初始化客户端实例

        Args:
            api_key: API 鉴权密钥，格式为 ``as-xxxxxxxxxxxx``
            base_url: 服务基础 URL，默认为官方地址
            timeout: HTTP 请求超时时间（秒），默认 30 秒

        Raises:
            YunQiZhiLianError: 当 api_key 为空时抛出
        """
        if not api_key or not api_key.strip():
            raise YunQiZhiLianError("API Key 不能为空")

        self.api_key: str = api_key.strip()
        self.base_url: str = base_url.rstrip("/")
        self.timeout: int = timeout

        # 创建会话，复用连接
        self._session: requests.Session = requests.Session()
        self._session.headers.update({
            "Authorization": self.api_key,
            "User-Agent": "yqzl-ai-sdk-python/1.0.0",
        })

        logger.debug("云启智联客户端已初始化，服务地址: %s", self.base_url)

    # ------------------------------------------------------------------
    # 公共 API 方法
    # ------------------------------------------------------------------

    def parse_bank_receipt(
        self,
        file: Union[str, Path, IO[bytes], None] = None,
        file_url: Optional[str] = None,
        callback_url: Optional[str] = None,
    ) -> TaskResponse:
        """提交银行回单解析任务

        支持单页多张回单自动裁剪识别。

        Args:
            file: 待解析文件，支持文件路径（str/Path）或文件对象
            file_url: 待解析文件的公网可访问 URL
            callback_url: 解析完成后的回调通知 URL（可选）

        Returns:
            TaskResponse: 包含 task_id 的响应对象

        Raises:
            YunQiZhiLianError: 参数校验失败
            APIError: 服务端返回错误
        """
        return self._submit_task(self._PATH_BANK_RECEIPT, file, file_url, callback_url)

    def parse_bank_statement(
        self,
        file: Union[str, Path, IO[bytes], None] = None,
        file_url: Optional[str] = None,
        callback_url: Optional[str] = None,
    ) -> TaskResponse:
        """提交银行对账单解析任务

        Args:
            file: 待解析文件，支持文件路径（str/Path）或文件对象
            file_url: 待解析文件的公网可访问 URL
            callback_url: 解析完成后的回调通知 URL（可选）

        Returns:
            TaskResponse: 包含 task_id 的响应对象

        Raises:
            YunQiZhiLianError: 参数校验失败
            APIError: 服务端返回错误
        """
        return self._submit_task(self._PATH_BANK_STATEMENT, file, file_url, callback_url)

    def parse_invoice(
        self,
        file: Union[str, Path, IO[bytes], None] = None,
        file_url: Optional[str] = None,
        callback_url: Optional[str] = None,
    ) -> TaskResponse:
        """提交发票解析任务

        Args:
            file: 待解析文件，支持文件路径（str/Path）或文件对象
            file_url: 待解析文件的公网可访问 URL
            callback_url: 解析完成后的回调通知 URL（可选）

        Returns:
            TaskResponse: 包含 task_id 的响应对象

        Raises:
            YunQiZhiLianError: 参数校验失败
            APIError: 服务端返回错误
        """
        return self._submit_task(self._PATH_INVOICE, file, file_url, callback_url)

    def parse_file(
        self,
        file: Union[str, Path, IO[bytes], None] = None,
        file_url: Optional[str] = None,
        callback_url: Optional[str] = None,
    ) -> TaskResponse:
        """提交通用文件解析任务

        Args:
            file: 待解析文件，支持文件路径（str/Path）或文件对象
            file_url: 待解析文件的公网可访问 URL
            callback_url: 解析完成后的回调通知 URL（可选）

        Returns:
            TaskResponse: 包含 task_id 的响应对象

        Raises:
            YunQiZhiLianError: 参数校验失败
            APIError: 服务端返回错误
        """
        return self._submit_task(self._PATH_FILE_PARSING, file, file_url, callback_url)

    def get_result(self, task_id: str) -> ParseResult:
        """查询异步任务解析结果

        如果任务尚未完成，将抛出 ``TaskPendingError`` 异常。

        Args:
            task_id: 任务唯一标识

        Returns:
            ParseResult: 解析结果对象

        Raises:
            TaskPendingError: 任务仍在处理中
            APIError: 服务端返回错误
        """
        if not task_id or not task_id.strip():
            raise YunQiZhiLianError("task_id 不能为空")

        url = self._build_url(self._PATH_ASYNC_RESULT)

        logger.debug("查询任务结果: %s", task_id)

        response = self._session.post(
            url,
            data={"task_id": task_id},
            timeout=self.timeout,
        )
        data = self._handle_response(response)

        code = data.get("code")
        if code == 3007:
            raise TaskPendingError(task_id=task_id, msg=data.get("msg"))

        self._check_error_code(data)

        return ParseResult.from_dict(data)

    def wait_for_result(
        self,
        task_id: str,
        max_retries: int = 30,
        interval: float = 2.0,
    ) -> ParseResult:
        """轮询等待任务完成并返回结果

        以固定间隔反复查询任务状态，直到任务完成或超出最大重试次数。

        Args:
            task_id: 任务唯一标识
            max_retries: 最大轮询次数，默认 30 次
            interval: 轮询间隔（秒），默认 2 秒

        Returns:
            ParseResult: 解析结果对象

        Raises:
            YunQiZhiLianError: 超出最大轮询次数仍未完成
            APIError: 服务端返回非 3007 错误

        Example::

            result = client.wait_for_result("task-uuid", max_retries=60, interval=3)
            print(f"共解析 {result.total_pages} 页")
        """
        if not task_id or not task_id.strip():
            raise YunQiZhiLianError("task_id 不能为空")

        logger.info("开始轮询任务 [%s]，最大重试 %d 次，间隔 %.1f 秒", task_id, max_retries, interval)

        for attempt in range(1, max_retries + 1):
            try:
                result = self.get_result(task_id)
                logger.info("任务 [%s] 已完成，共轮询 %d 次", task_id, attempt)
                return result
            except TaskPendingError:
                logger.debug("任务 [%s] 尚未完成，第 %d/%d 次轮询", task_id, attempt, max_retries)
                if attempt < max_retries:
                    time.sleep(interval)

        raise YunQiZhiLianError(
            f"任务 [{task_id}] 在 {max_retries} 次轮询后仍未完成，"
            f"建议稍后手动查询或检查任务状态"
        )

    def ping(self) -> bool:
        """连通性测试

        向服务端发送一个轻量请求以验证网络连通性和 API Key 有效性。

        Returns:
            bool: 连通且认证成功返回 True，否则返回 False
        """
        try:
            # 使用异步结果查询接口做 ping，传入无效 task_id
            # 如果认证通过，会返回参数错误或任务不存在类错误
            # 如果认证失败，会返回 3017
            url = self._build_url(self._PATH_ASYNC_RESULT)
            response = self._session.post(
                url,
                data={"task_id": "ping"},
                timeout=min(self.timeout, 10),
            )
            # 能收到任何响应即表示网络连通
            if response.status_code == 200:
                data = response.json()
                code = data.get("code")
                if code == 3017:
                    logger.warning("连通性测试：认证失败，请检查 API Key")
                    return False
                # 其他错误码（如参数错误）表示网络和认证均正常
                logger.debug("连通性测试成功，服务端响应码: %s", code)
                return True
            return False
        except Exception as exc:
            logger.warning("连通性测试失败: %s", exc)
            return False

    # ------------------------------------------------------------------
    # 上下文管理器
    # ------------------------------------------------------------------

    def __enter__(self) -> "YunQiZhiLian":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def close(self) -> None:
        """关闭客户端，释放 HTTP 会话资源"""
        self._session.close()
        logger.debug("云启智联客户端已关闭")

    # ------------------------------------------------------------------
    # 内部方法
    # ------------------------------------------------------------------

    def _build_url(self, path: str) -> str:
        """拼接完整 URL"""
        return f"{self.base_url}{path}"

    def _submit_task(
        self,
        endpoint: str,
        file: Union[str, Path, IO[bytes], None] = None,
        file_url: Optional[str] = None,
        callback_url: Optional[str] = None,
    ) -> TaskResponse:
        """提交解析任务的通用逻辑

        Args:
            endpoint: 接口路径
            file: 文件路径或文件对象
            file_url: 文件 URL
            callback_url: 回调 URL

        Returns:
            TaskResponse 实例
        """
        # 参数校验：file 和 file_url 至少提供一个
        if file is None and file_url is None:
            raise YunQiZhiLianError("参数错误：file 和 file_url 至少需要提供一个")

        url = self._build_url(endpoint)

        # 构造请求
        form_data: Dict[str, Any] = {}
        files_payload = None

        if file_url:
            form_data["file_url"] = file_url

        if callback_url:
            form_data["callback_url"] = callback_url

        if file is not None:
            # 处理文件路径（str 或 Path）
            if isinstance(file, (str, Path)):
                file_path = Path(file)
                self._validate_file(file_path)
                file_obj = open(file_path, "rb")
                filename = file_path.name
                content_type = self._guess_content_type(file_path)
                files_payload = {"file": (filename, file_obj, content_type)}
            else:
                # 文件对象
                filename = getattr(file, "name", "upload.bin")
                if isinstance(filename, str) and "/" in filename:
                    filename = filename.rsplit("/", 1)[-1]
                if isinstance(filename, str) and "\\" in filename:
                    filename = filename.rsplit("\\", 1)[-1]
                content_type = self._guess_content_type(Path(filename))
                files_payload = {"file": (filename, file, content_type)}

        logger.debug(
            "提交解析任务 -> %s (file=%s, file_url=%s, callback_url=%s)",
            endpoint,
            "已提供" if file else "未提供",
            file_url or "未提供",
            callback_url or "未提供",
        )

        try:
            response = self._session.post(
                url,
                data=form_data,
                files=files_payload,
                timeout=self.timeout,
            )
        except requests.exceptions.Timeout:
            raise APIError(code=3019, msg="HTTP 请求超时")
        except requests.exceptions.ConnectionError as exc:
            raise YunQiZhiLianError(f"网络连接失败，请检查服务地址是否正确: {exc}")
        except requests.exceptions.RequestException as exc:
            raise YunQiZhiLianError(f"HTTP 请求异常: {exc}")

        data = self._handle_response(response)
        self._check_error_code(data)

        return TaskResponse.from_dict(data)

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """处理 HTTP 响应

        Args:
            response: requests 响应对象

        Returns:
            解析后的 JSON 字典

        Raises:
            YunQiZhiLianError: 响应格式异常
        """
        logger.debug("HTTP 响应状态码: %d", response.status_code)

        if response.status_code != 200:
            raise YunQiZhiLianError(
                f"HTTP 请求失败，状态码: {response.status_code}，"
                f"响应: {response.text[:500]}"
            )

        try:
            data = response.json()
        except ValueError:
            raise YunQiZhiLianError(
                f"服务端返回了非 JSON 格式的响应: {response.text[:500]}"
            )

        logger.debug("服务端响应: code=%s, msg=%s", data.get("code"), data.get("msg"))
        return data

    def _check_error_code(self, data: Dict[str, Any]) -> None:
        """检查响应错误码，若为非成功状态则抛出对应异常

        Args:
            data: 服务端返回的 JSON 字典

        Raises:
            AuthenticationError: 认证失败（3017）
            RateLimitError: 频率超限（3016）
            APIError: 其他业务错误
        """
        code = data.get("code")
        msg = data.get("msg", "未知错误")

        if code == 1000:
            return

        if code == 3017:
            raise AuthenticationError(msg)
        if code == 3016:
            raise RateLimitError(msg)

        raise APIError(code=code, msg=msg)

    @staticmethod
    def _validate_file(file_path: Path) -> None:
        """校验本地文件是否存在且格式合法

        Args:
            file_path: 文件路径

        Raises:
            YunQiZhiLianError: 文件不存在或格式不支持
        """
        if not file_path.exists():
            raise YunQiZhiLianError(f"文件不存在: {file_path}")

        if not file_path.is_file():
            raise YunQiZhiLianError(f"指定路径不是一个文件: {file_path}")

        ext = file_path.suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise YunQiZhiLianError(
                f"不支持的文件格式 '{ext}'，"
                f"支持的格式: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
            )

    @staticmethod
    def _guess_content_type(file_path: Path) -> str:
        """根据文件扩展名推断 MIME 类型

        Args:
            file_path: 文件路径

        Returns:
            MIME 类型字符串
        """
        ext = file_path.suffix.lower()
        content_type_map = {
            ".pdf": "application/pdf",
            ".png": "image/png",
            ".jpeg": "image/jpeg",
            ".jpg": "image/jpeg",
            ".bmp": "image/bmp",
            ".gif": "image/gif",
        }
        return content_type_map.get(ext, "application/octet-stream")

    def __repr__(self) -> str:
        masked_key = self.api_key[:6] + "****" + self.api_key[-4:] if len(self.api_key) > 10 else "****"
        return f"YunQiZhiLian(base_url={self.base_url!r}, api_key={masked_key!r})"
