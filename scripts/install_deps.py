#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
install_deps.py - 安装字体审查工具所需的 Python 依赖
优先安装到 workbuddy 隔离环境
"""

import subprocess
import sys
import os

PYTHON = r"C:\Users\zyrenguangke\.workbuddy\binaries\python\envs\default\Scripts\python.exe"
PIP    = r"C:\Users\zyrenguangke\.workbuddy\binaries\python\envs\default\Scripts\pip.exe"
BASE_PYTHON = r"C:\Users\zyrenguangke\.workbuddy\binaries\python\versions\3.13.12\python.exe"
VENV_DIR    = r"C:\Users\zyrenguangke\.workbuddy\binaries\python\envs\default"

PACKAGES = [
    "pdfplumber",   # PDF 文字提取（首选）
    "pymupdf",      # PyMuPDF 备选
    "pypdf",        # pypdf 兜底
    "python-docx",  # docx 额外处理（可选）
]

def ensure_venv():
    if not os.path.exists(PYTHON):
        print(f"创建 venv: {VENV_DIR}")
        subprocess.run([BASE_PYTHON, "-m", "venv", VENV_DIR], check=True)
    else:
        print(f"已有 venv: {VENV_DIR}")

def install():
    ensure_venv()
    for pkg in PACKAGES:
        print(f"安装 {pkg} ...")
        result = subprocess.run(
            [PIP, "install", pkg],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            print(f"  ✓ {pkg}")
        else:
            print(f"  ✗ {pkg} 安装失败:\n{result.stderr[:300]}")

if __name__ == "__main__":
    install()
    print("\n依赖安装完成。")
