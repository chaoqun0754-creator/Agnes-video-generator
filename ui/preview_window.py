# -*- coding: utf-8 -*-
"""预览窗口模块"""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import requests
from io import BytesIO

class PreviewWindow:
    """图片预览窗口"""

    def __init__(self, parent, image_url: str, title: str = "图片预览"):
        """初始化预览窗口"""
        self.parent = parent
        self.image_url = image_url

        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("800x600")
        self.window.transient(parent)

        # 居中显示
        self.window.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 800) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 600) // 2
        self.window.geometry(f"+{x}+{y}")

        self._load_image()

    def _load_image(self):
        """加载并显示图片"""
        try:
            # 下载图片
            response = requests.get(self.image_url)
            response.raise_for_status()

            # 打开图片
            img = Image.open(BytesIO(response.content))

            # 调整大小以适应窗口
            max_width = 780
            max_height = 550

            ratio = min(max_width / img.width, max_height / img.height)
            new_width = int(img.width * ratio)
            new_height = int(img.height * ratio)

            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            # 显示图片
            self.photo = ImageTk.PhotoImage(img)

            label = ttk.Label(self.window, image=self.photo)
            label.pack(expand=True)

            # 添加关闭按钮
            btn_frame = ttk.Frame(self.window)
            btn_frame.pack(pady=10)

            ttk.Button(
                btn_frame,
                text="关闭",
                command=self.window.destroy
            ).pack()

        except Exception as e:
            # 显示错误信息
            ttk.Label(
                self.window,
                text=f"无法加载图片:\n{str(e)}",
                foreground="red"
            ).pack(expand=True)
