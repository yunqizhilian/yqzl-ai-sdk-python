# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 SDK - 数据模型模块

本模块定义了 SDK 中使用的所有数据类，基于 dataclasses 实现，
提供类型安全的请求/响应数据结构。
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class TaskResponse:
    """任务提交响应

    调用解析接口成功后返回的响应数据。

    Attributes:
        code: 响应状态码，1000 表示成功
        msg: 响应消息
        task_id: 任务唯一标识，用于后续查询结果
        data: 响应附加数据
    """

    code: int
    msg: str
    task_id: str
    data: Any = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TaskResponse":
        """从字典创建 TaskResponse 实例

        Args:
            data: 服务端返回的 JSON 响应字典

        Returns:
            TaskResponse 实例
        """
        return cls(
            code=data.get("code", -1),
            msg=data.get("msg", ""),
            task_id=data.get("task_id", ""),
            data=data.get("data"),
        )

    @property
    def is_success(self) -> bool:
        """判断任务提交是否成功"""
        return self.code == 1000


@dataclass
class ReceiptData:
    """银行回单解析数据

    Attributes:
        bank_name: 银行名称
        create_date: 交易日期
        expend_customer: 付款方户名
        expend_account: 付款方账号
        income_customer: 收款方户名
        income_account: 收款方账号
        amount: 交易金额
        abstract: 摘要
        remark: 备注/用途
        trans_no: 交易流水号
        cur_name: 币种
        image_url: 裁剪后的回单图片 URL
        raw: 原始字段字典（包含所有未映射字段）
    """

    bank_name: Optional[str] = None
    create_date: Optional[str] = None
    expend_customer: Optional[str] = None
    expend_account: Optional[str] = None
    income_customer: Optional[str] = None
    income_account: Optional[str] = None
    amount: Optional[float] = None
    abstract: Optional[str] = None
    remark: Optional[str] = None
    trans_no: Optional[str] = None
    cur_name: Optional[str] = None
    image_url: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ReceiptData":
        """从字典创建 ReceiptData 实例

        Args:
            data: 单条解析结果字典

        Returns:
            ReceiptData 实例
        """
        return cls(
            bank_name=data.get("bankName"),
            create_date=data.get("createDate"),
            expend_customer=data.get("expendCustomer"),
            expend_account=data.get("expendAccount"),
            income_customer=data.get("incomeCustomer"),
            income_account=data.get("incomeAccount"),
            amount=data.get("amount"),
            abstract=data.get("abstract"),
            remark=data.get("remark"),
            trans_no=data.get("transNo"),
            cur_name=data.get("curName"),
            image_url=data.get("image_url"),
            raw=data,
        )


@dataclass
class PageData:
    """单页解析结果

    Attributes:
        page_index: 页码索引（从 1 开始）
        page_data: 该页解析出的数据列表
    """

    page_index: int
    page_data: List[Dict[str, Any]]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PageData":
        """从字典创建 PageData 实例

        Args:
            data: 单页解析结果字典

        Returns:
            PageData 实例
        """
        return cls(
            page_index=data.get("page_index", 0),
            page_data=data.get("page_data", []),
        )

    def get_receipts(self) -> List[ReceiptData]:
        """将 page_data 转换为 ReceiptData 对象列表

        Returns:
            ReceiptData 对象列表
        """
        return [ReceiptData.from_dict(item) for item in self.page_data]


@dataclass
class ParseResult:
    """解析结果

    调用 get_result 成功后返回的完整解析数据。

    Attributes:
        code: 响应状态码，1000 表示成功
        msg: 响应消息
        pages: 各页解析结果列表
        raw: 完整的原始响应字典
    """

    code: int
    msg: str
    pages: List[PageData]
    raw: Dict[str, Any]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ParseResult":
        """从字典创建 ParseResult 实例

        Args:
            data: 服务端返回的完整 JSON 响应字典

        Returns:
            ParseResult 实例
        """
        raw_data = data.get("data", [])
        pages = [PageData.from_dict(page) for page in raw_data] if isinstance(raw_data, list) else []
        return cls(
            code=data.get("code", -1),
            msg=data.get("msg", ""),
            pages=pages,
            raw=data,
        )

    @property
    def is_success(self) -> bool:
        """判断解析是否成功"""
        return self.code == 1000

    @property
    def total_pages(self) -> int:
        """返回解析的总页数"""
        return len(self.pages)

    def all_receipts(self) -> List[ReceiptData]:
        """获取所有页面的回单解析数据

        Returns:
            所有页面的 ReceiptData 对象列表
        """
        receipts = []
        for page in self.pages:
            receipts.extend(page.get_receipts())
        return receipts

    def all_page_data(self) -> List[Dict[str, Any]]:
        """获取所有页面的原始解析数据（扁平化）

        Returns:
            所有页面的解析数据字典列表
        """
        result = []
        for page in self.pages:
            result.extend(page.page_data)
        return result
