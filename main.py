# -*- coding: utf-8 -*-
"""
Agnes Video Generator - GUI 版本
基于 Agnes-Video-V2.0 的图形界面视频生成工具
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MainWindow
from utils.config import Config

def main():
    """主函数"""
    # 加载配置
    config = Config()

    # 创建并运行主窗口
    app = MainWindow(config)
    app.run()

if __name__ == "__main__":
    main()
