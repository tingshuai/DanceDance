#!/bin/bash
# 重新生成 AppIcon.icns、Windows 图标和预览图。需要 Python 3 与 Pillow。
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/make-icon.py
