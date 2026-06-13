# -*- coding: utf-8 -*-
"""
云启智联 AI 文档解析服务 Python SDK 安装配置
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="yqzl-ai-sdk",
    version="1.0.0",
    author="云启智联",
    author_email="support@yqzl.ai",
    description="云启智联 AI 文档解析服务 Python SDK",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yunqi-zhilian/yqzl-ai-sdk-python",
    packages=find_packages(exclude=["examples", "tests"]),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.20.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "responses>=0.23.0",
        ],
    },
    keywords="ocr, ai, document-parsing, bank-receipt, invoice, yunqi-zhilian",
    project_urls={
        "API 文档": "http://8.135.62.13:5000",
        "体验中心": "http://8.135.62.13:5000",
    },
)
