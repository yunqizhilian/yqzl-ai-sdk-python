# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 SDK - 回调通知示例

本示例演示了如何使用回调通知机制：
1. 提交解析任务时指定 callback_url 参数
2. 任务完成后，服务端将主动向 callback_url 发送 POST 请求通知结果
3. 使用 Flask 搭建简单的回调接收服务

这种模式适用于生产环境中不希望主动轮询的场景，
可以有效减少无效请求，提高效率。

使用前请替换 YOUR_API_KEY 为您的实际 API Key，
并修改 CALLBACK_URL 为您的回调服务公网地址。

运行方式：
  1. 安装 Flask: pip install flask
  2. 启动回调服务: python with_callback.py
  3. 在另一个终端提交任务，或等待回调触发
"""

import json
import threading
import time

from yqzl_sdk import (
    YunQiZhiLian,
    YunQiZhiLianError,
)

# =====================================================================
# 配置参数
# =====================================================================
API_KEY = "as-xxxxxxxxxxxx"                  # 请替换为您的 API Key
CALLBACK_URL = "http://your-server.com:5001/callback/yqzl"  # 回调地址
CALLBACK_HOST = "0.0.0.0"                    # 回调服务监听地址
CALLBACK_PORT = 5001                         # 回调服务端口


def start_callback_server():
    """启动一个简单的 Flask 回调接收服务

    该服务监听指定端口，接收服务端推送的解析完成通知。
    """
    try:
        from flask import Flask, request as flask_request
    except ImportError:
        print("请先安装 Flask: pip install flask")
        return None

    app = Flask(__name__)

    # 存储接收到的回调数据
    received_callbacks = []

    @app.route("/callback/yqzl", methods=["POST"])
    def handle_callback():
        """处理云启智联的解析完成回调"""
        data = flask_request.get_json(silent=True) or flask_request.form.to_dict()

        print("\n" + "=" * 60)
        print("收到解析完成回调通知！")
        print("=" * 60)
        print(f"请求方式: POST")
        print(f"Content-Type: {flask_request.content_type}")
        print(f"回调数据:")
        print(json.dumps(data, ensure_ascii=False, indent=2))
        print("=" * 60)

        received_callbacks.append(data)

        # 返回成功响应，告知服务端已收到
        return json.dumps({"code": 0, "msg": "ok"}), 200

    @app.route("/callbacks", methods=["GET"])
    def list_callbacks():
        """查看已接收的所有回调记录（调试用）"""
        return json.dumps(received_callbacks, ensure_ascii=False, indent=2), 200

    # 在后台线程启动 Flask
    def run_server():
        print(f"回调服务已启动: http://{CALLBACK_HOST}:{CALLBACK_PORT}/callback/yqzl")
        print(f"查看回调记录: http://localhost:{CALLBACK_PORT}/callbacks")
        app.run(host=CALLBACK_HOST, port=CALLBACK_PORT, debug=False, use_reloader=False)

    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()
    time.sleep(1)  # 等待服务启动

    return app


def submit_task_with_callback():
    """提交带有回调通知的解析任务"""
    client = YunQiZhiLian(api_key=API_KEY)

    print("=" * 60)
    print("提交带回调通知的解析任务")
    print("=" * 60)

    try:
        # 方式 1：通过 URL 提交（适用于文件已有公网地址的场景）
        resp = client.parse_bank_receipt(
            file_url="https://example.com/sample_receipt.pdf",
            callback_url=CALLBACK_URL,
        )
        print(f"任务已提交，task_id: {resp.task_id}")
        print(f"回调地址: {CALLBACK_URL}")
        print("\n任务完成后，服务端将自动向回调地址推送结果通知。")
        print("无需轮询，等待回调即可。")

        # 方式 2：上传本地文件并提交
        # resp = client.parse_bank_receipt(
        #     file="sample_receipt.pdf",
        #     callback_url=CALLBACK_URL,
        # )

        # 方式 3：其他解析类型同样支持回调
        # resp = client.parse_invoice(
        #     file="invoice.jpg",
        #     callback_url=CALLBACK_URL,
        # )
        # resp = client.parse_bank_statement(
        #     file="statement.pdf",
        #     callback_url=CALLBACK_URL,
        # )

    except YunQiZhiLianError as e:
        print(f"提交任务失败: {e.message}")
    finally:
        client.close()

    return resp


def main():
    """主函数：启动回调服务并提交任务"""
    print("云启智联回调通知示例\n")

    # 步骤 1：启动本地回调接收服务
    print("步骤 1: 启动回调接收服务...")
    app = start_callback_server()
    if app is None:
        return

    # 步骤 2：提交带回调的解析任务
    print("\n步骤 2: 提交解析任务（带回调通知）...")
    try:
        resp = submit_task_with_callback()
    except Exception as e:
        print(f"提交任务异常: {e}")
        return

    # 步骤 3：等待回调（实际生产环境中通常不需要等待）
    print("\n步骤 3: 等待回调通知...")
    print("（按 Ctrl+C 退出）\n")

    try:
        # 保持主线程运行，等待回调
        # 在实际生产环境中，您的 Web 服务框架会持续运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n程序已退出")


if __name__ == "__main__":
    main()
