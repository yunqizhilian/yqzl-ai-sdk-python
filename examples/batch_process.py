# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 SDK - 批量处理示例

本示例演示了如何批量提交多个文件的解析任务，
然后统一轮询获取所有任务的解析结果。

批量处理流程：
1. 扫描指定目录下的所有 PDF/图片文件
2. 逐个提交解析任务，收集 task_id
3. 统一轮询所有任务的结果
4. 汇总输出解析数据

使用前请替换 YOUR_API_KEY 为您的实际 API Key，
并修改 SCAN_DIR 为实际的文件目录路径。
"""

import os
import time
from collections import defaultdict

from yqzl_sdk import (
    YunQiZhiLian,
    YunQiZhiLianError,
    TaskPendingError,
    APIError,
)


def batch_process():
    # 配置参数
    api_key = "as-xxxxxxxxxxxx"  # 请替换为您的 API Key
    scan_dir = "./receipts/"     # 待解析文件所在目录
    max_retries = 60             # 单个任务最大轮询次数
    poll_interval = 3.0          # 轮询间隔（秒）

    # 支持的文件扩展名
    supported_extensions = {".pdf", ".png", ".jpeg", ".jpg", ".bmp", ".gif"}

    client = YunQiZhiLian(api_key=api_key)

    # =====================================================================
    # 阶段 1：扫描文件并提交任务
    # =====================================================================
    print("=" * 60)
    print("阶段 1：扫描文件并提交解析任务")
    print("=" * 60)

    if not os.path.isdir(scan_dir):
        print(f"目录 {scan_dir} 不存在，请先创建并放入待解析文件")
        return

    # 收集所有待处理文件
    files = [
        f for f in os.listdir(scan_dir)
        if os.path.splitext(f)[1].lower() in supported_extensions
    ]

    if not files:
        print(f"目录 {scan_dir} 中未找到支持的文件")
        return

    print(f"共发现 {len(files)} 个文件待处理\n")

    # 提交任务并记录 task_id
    tasks = {}  # {filename: task_id}
    failed_files = []

    for idx, filename in enumerate(files, 1):
        filepath = os.path.join(scan_dir, filename)
        try:
            resp = client.parse_bank_receipt(file=filepath)
            tasks[filename] = resp.task_id
            print(f"[{idx}/{len(files)}] {filename} -> 任务已提交: {resp.task_id}")

            # 简单限流：每次提交间隔 0.5 秒，避免触发频率限制
            if idx < len(files):
                time.sleep(0.5)

        except APIError as e:
            print(f"[{idx}/{len(files)}] {filename} -> API 错误 [{e.code}]: {e.msg}")
            failed_files.append((filename, str(e)))
        except YunQiZhiLianError as e:
            print(f"[{idx}/{len(files)}] {filename} -> 错误: {e.message}")
            failed_files.append((filename, str(e)))

    print(f"\n提交完成：成功 {len(tasks)} 个，失败 {len(failed_files)} 个")

    if not tasks:
        print("没有成功提交的任务，退出")
        return

    # =====================================================================
    # 阶段 2：轮询所有任务结果
    # =====================================================================
    print("\n" + "=" * 60)
    print("阶段 2：轮询获取解析结果")
    print("=" * 60)

    # 等待一段时间让服务端开始处理
    print("\n等待 5 秒后开始查询结果...")
    time.sleep(5)

    results = {}          # {filename: ParseResult}
    pending_tasks = dict(tasks)  # 待完成的任务副本
    attempt = 0

    while pending_tasks and attempt < max_retries:
        attempt += 1
        completed_in_round = []

        print(f"\n--- 第 {attempt}/{max_retries} 轮查询（剩余 {len(pending_tasks)} 个任务）---")

        for filename, task_id in pending_tasks.items():
            try:
                result = client.get_result(task_id)
                results[filename] = result
                completed_in_round.append(filename)
                print(f"  [完成] {filename} - 共 {result.total_pages} 页")

            except TaskPendingError:
                # 任务仍在处理中，静默跳过
                pass

            except APIError as e:
                print(f"  [错误] {filename} - API 错误 [{e.code}]: {e.msg}")
                failed_files.append((filename, f"API 错误 [{e.code}]"))
                completed_in_round.append(filename)  # 从待处理列表移除

            except YunQiZhiLianError as e:
                print(f"  [错误] {filename} - {e.message}")
                failed_files.append((filename, str(e)))
                completed_in_round.append(filename)

        # 移除已完成的任务
        for fn in completed_in_round:
            del pending_tasks[fn]

        if pending_tasks:
            print(f"  仍有 {len(pending_tasks)} 个任务未完成，等待 {poll_interval} 秒...")
            time.sleep(poll_interval)

    # 处理超时的任务
    if pending_tasks:
        print(f"\n以下 {len(pending_tasks)} 个任务超时未完成:")
        for filename, task_id in pending_tasks.items():
            print(f"  - {filename} (task_id: {task_id})")
            failed_files.append((filename, "轮询超时"))

    # =====================================================================
    # 阶段 3：汇总结果
    # =====================================================================
    print("\n" + "=" * 60)
    print("阶段 3：结果汇总")
    print("=" * 60)

    total_receipts = 0
    total_amount = 0.0

    for filename, result in results.items():
        receipts = result.all_receipts()
        total_receipts += len(receipts)

        print(f"\n[{filename}] 共 {result.total_pages} 页, {len(receipts)} 张回单")

        for i, receipt in enumerate(receipts, 1):
            amount = receipt.amount or 0.0
            total_amount += amount
            print(
                f"  {i}. {receipt.bank_name} | "
                f"{receipt.create_date} | "
                f"金额: {amount:,.2f} | "
                f"{receipt.expend_customer} -> {receipt.income_customer}"
            )

    print(f"\n{'=' * 60}")
    print(f"汇总统计:")
    print(f"  成功解析文件: {len(results)} 个")
    print(f"  失败文件: {len(failed_files)} 个")
    print(f"  总回单数: {total_receipts} 张")
    print(f"  总金额: {total_amount:,.2f} 元")
    print(f"{'=' * 60}")

    if failed_files:
        print("\n失败文件清单:")
        for filename, reason in failed_files:
            print(f"  - {filename}: {reason}")

    # 关闭客户端
    client.close()


if __name__ == "__main__":
    batch_process()
