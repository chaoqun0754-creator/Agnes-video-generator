# -*- coding: utf-8 -*-
"""设置对话框模块"""

import tkinter as tk
from tkinter import ttk, messagebox
import os

class SettingsDialog:
    """设置对话框"""

    def __init__(self, parent, config):
        """初始化设置对话框"""
        self.parent = parent
        self.config = config
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("设置")
        self.dialog.geometry("550x580")
        self.dialog.minsize(500, 550)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # 居中显示
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 550) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 580) // 2
        self.dialog.geometry(f"+{x}+{y}")

        self._create_ui()
        self._load_settings()

    def _create_ui(self):
        """创建界面"""
        # 主容器
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ========== API 配置 ==========
        api_frame = ttk.LabelFrame(main_frame, text="API 配置", padding=10)
        api_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(api_frame, text="API Base URL:").pack(anchor=tk.W)
        self.api_base_var = tk.StringVar()
        ttk.Entry(api_frame, textvariable=self.api_base_var).pack(fill=tk.X, pady=(0, 10))

        ttk.Label(api_frame, text="API Key:").pack(anchor=tk.W)
        self.api_key_var = tk.StringVar()
        ttk.Entry(api_frame, textvariable=self.api_key_var, show="*").pack(fill=tk.X)

        # ========== 生成参数 ==========
        params_frame = ttk.LabelFrame(main_frame, text="默认生成参数", padding=10)
        params_frame.pack(fill=tk.X, pady=(0, 15))

        # 使用网格布局
        grid_frame = ttk.Frame(params_frame)
        grid_frame.pack(fill=tk.X)

        ttk.Label(grid_frame, text="默认宽度:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.width_var = tk.StringVar()
        ttk.Entry(grid_frame, textvariable=self.width_var, width=10).grid(row=0, column=1, sticky=tk.W)

        ttk.Label(grid_frame, text="默认高度:").grid(row=0, column=2, sticky=tk.W, padx=(20, 10))
        self.height_var = tk.StringVar()
        ttk.Entry(grid_frame, textvariable=self.height_var, width=10).grid(row=0, column=3, sticky=tk.W)

        ttk.Label(grid_frame, text="默认帧数:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.frames_var = tk.StringVar()
        ttk.Entry(grid_frame, textvariable=self.frames_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=(10, 0))

        ttk.Label(grid_frame, text="默认帧率:").grid(row=1, column=2, sticky=tk.W, padx=(20, 10), pady=(10, 0))
        self.fps_var = tk.StringVar()
        ttk.Entry(grid_frame, textvariable=self.fps_var, width=10).grid(row=1, column=3, sticky=tk.W, pady=(10, 0))

        ttk.Label(grid_frame, text="轮询间隔(秒):").grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.poll_var = tk.StringVar()
        ttk.Entry(grid_frame, textvariable=self.poll_var, width=10).grid(row=2, column=1, sticky=tk.W, pady=(10, 0))

        # ========== 输出目录 ==========
        output_frame = ttk.LabelFrame(main_frame, text="输出设置", padding=10)
        output_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(output_frame, text="默认输出目录:").pack(anchor=tk.W)
        dir_frame = ttk.Frame(output_frame)
        dir_frame.pack(fill=tk.X)

        self.output_dir_var = tk.StringVar()
        ttk.Entry(dir_frame, textvariable=self.output_dir_var).pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Button(
            dir_frame,
            text="浏览",
            command=self._browse_output_dir
        ).pack(side=tk.RIGHT, padx=(5, 0))

        ttk.Label(
            output_frame,
            text="留空则使用用户目录",
            foreground="gray"
        ).pack(anchor=tk.W, pady=(5, 0))

        # ========== 按钮 ==========
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))

        ttk.Button(
            btn_frame,
            text="保存",
            command=self._save_settings
        ).pack(side=tk.RIGHT, padx=(5, 0))

        ttk.Button(
            btn_frame,
            text="取消",
            command=self.dialog.destroy
        ).pack(side=tk.RIGHT)

        ttk.Button(
            btn_frame,
            text="恢复默认",
            command=self._reset_defaults
        ).pack(side=tk.LEFT)

    def _load_settings(self):
        """加载设置"""
        self.api_base_var.set(self.config.get("api_base", "https://apihub.agnes-ai.com"))
        self.api_key_var.set(self.config.get_api_key())
        self.width_var.set(str(self.config.get("default_width", 1152)))
        self.height_var.set(str(self.config.get("default_height", 768)))
        self.frames_var.set(str(self.config.get("default_frames", 121)))
        self.fps_var.set(str(self.config.get("default_fps", 24)))
        self.poll_var.set(str(self.config.get("poll_interval", 5)))
        self.output_dir_var.set(self.config.get("output_dir", ""))

    def _save_settings(self):
        """保存设置"""
        try:
            # 验证输入
            width = int(self.width_var.get())
            height = int(self.height_var.get())
            frames = int(self.frames_var.get())
            fps = int(self.fps_var.get())
            poll = int(self.poll_var.get())

            if width <= 0 or height <= 0:
                raise ValueError("宽度和高度必须大于 0")
            if frames <= 0 or frames > 441:
                raise ValueError("帧数必须在 1-441 之间")
            if fps <= 0 or fps > 60:
                raise ValueError("帧率必须在 1-60 之间")
            if poll <= 0:
                raise ValueError("轮询间隔必须大于 0")

            # 保存配置
            self.config.set("api_base", self.api_base_var.get().strip())
            self.config.set_api_key(self.api_key_var.get().strip())
            self.config.set("default_width", width)
            self.config.set("default_height", height)
            self.config.set("default_frames", frames)
            self.config.set("default_fps", fps)
            self.config.set("poll_interval", poll)
            self.config.set("output_dir", self.output_dir_var.get().strip())

            if self.config.save():
                messagebox.showinfo("成功", "设置已保存！")
                self.dialog.destroy()
            else:
                messagebox.showerror("错误", "保存设置失败！")

        except ValueError as e:
            messagebox.showwarning("输入错误", str(e))

    def _browse_output_dir(self):
        """浏览输出目录"""
        from tkinter import filedialog
        dir_path = filedialog.askdirectory(title="选择输出目录")
        if dir_path:
            self.output_dir_var.set(dir_path)

    def _reset_defaults(self):
        """恢复默认设置"""
        self.api_base_var.set("https://apihub.agnes-ai.com")
        self.width_var.set("1152")
        self.height_var.set("768")
        self.frames_var.set("121")
        self.fps_var.set("24")
        self.poll_var.set("5")
        self.output_dir_var.set("")
