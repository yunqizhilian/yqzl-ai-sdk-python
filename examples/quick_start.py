# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 SDK - 快速入门示例

本示例演示了 SDK 的基本用法，包括：
- 初始化客户端
- 提交银行回单解析任务
- 提交发票解析任务
- 轮询等待解析结果
- 遍历并输出解析数据

使用前请替换 YOUR_API_KEY 为您的实际 API Key。
"""

from yqzl_sdk import (
    YunQiZhiLian,
    YunQiZhiLianError,
    AuthenticationError,
    APIError,
)


def main():
    # =========================================================================
    # 1. 初始化客户端
    # =========================================================================
    api_key = "as-xxxxxxxxxxxx"  # 请替换为您的 API Key
    client = YunQiZhiLian(api_key=api_key)

    # 可选：连通性测试
    if client.ping():
        print("服务连通正常，API Key 有效\n")
    else:
        print("连通性测试失败，请检查网络或 API Key")
        return

    # =========================================================================
    # 2. 银行回单解析（上传本地文件）
    # =========================================================================
    print("=" * 60)
    print("示例：银行回单解析")
    print("=" * 60)

    try:
        # 提交解析任务
        resp = client.parse_bank_receipt(file="sample_receipt.pdf")
        print(f"任务已提交，task_id: {resp.task_id}")

        # 轮询等待结果（最多等待 60 秒 = 30 次 x 2 秒间隔）
        result = client.wait_for_result(resp.task_id, max_retries=30, interval=2)

        print(f"解析完成！共 {result.total_pages} 页\n")

        # 遍历每页解析结果
        for page in result.pages:
            print(f"--- 第 {page.page_index} 页 ---")
            for receipt in page.get_receipts():
                print(f"  银行名称: {receipt.bank_name}")
                print(f"  交易日期: {receipt.create_date}")
                print(f"  付款方户名: {receipt.expend_customer}")
                print(f"  付款方账号: {receipt.expend_account}")
                print(f"  收款方户名: {receipt.income_customer}")
                print(f"  收款方账号: {receipt.income_account}")
                print(f"  交易金额: {receipt.amount}")
                print(f"  摘要: {receipt.abstract}")
                print(f"  用途: {receipt.remark}")
                print(f"  流水号: {receipt.trans_no}")
                print(f"  币种: {receipt.cur_name}")
                if receipt.image_url:
                    print(f"  回单图片: {receipt.image_url}")
                print()

    except FileNotFoundError:
        print("示例文件 sample_receipt.pdf 不存在，跳过此示例")
    except AuthenticationError:
        print("认证失败，请检查 API Key")
    except APIError as e:
        print(f"API 错误 [{e.code}]: {e.msg}")
    except YunQiZhiLianError as e:
        print(f"SDK 错误: {e.message}")

    # =========================================================================
    # 3. 发票解析（通过 URL）
    # =========================================================================
    print("=" * 60)
    print("示例：发票解析（URL 方式）")
    print("=" * 60)

    try:
        resp = client.parse_invoice(
            file_url="https://example.com/sample_invoice.jpg"
        )
        print(f"任务已提交，task_id: {resp.task_id}")

        result = client.wait_for_result(resp.task_id)

        print(f"解析完成！共 {result.total_pages} 页")
        for item in result.all_page_data():
            print(item)

    except YunQiZhiLianError as e:
        print(f"错误: {e.message}")

    # =========================================================================
    # 4. 使用上下文管理器（自动关闭连接）
    # =========================================================================
    print("=" * 60)
    print("示例：使用上下文管理器")
    print("=" * 60)

    try:
        with YunQiZhiLian(api_key=api_key) as c:
            resp = c.parse_file(file_url="https://example.com/sample.pdf")
            print(f"通用文件解析任务已提交: {resp.task_id}")
    except YunQiZhiLianError as e:
        print(f"错误: {e.message}")


if __name__ == "__main__":
    main()
