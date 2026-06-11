# -*- coding: utf-8 -*-
"""主窗口模块"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
import webbrowser
import os
import platform
import subprocess
import requests
from PIL import Image
from io import BytesIO
from datetime import datetime

from api.client import AgnesClient
from utils.config import Config
from ui.settings_dialog import SettingsDialog
from ui.preview_window import PreviewWindow

class MainWindow:
    """主窗口类"""

    def __init__(self, config: Config):
        """初始化主窗口"""
        self.config = config
        self.root = tk.Tk()
        self.root.title("Agnes Video Generator")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # 设置样式
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # 当前任务状态
        self.current_task = None
        self.is_generating = False
        self._lock = threading.Lock()

        # 创建 UI
        self._create_menu()
        self._create_main_layout()
        self._create_left_panel()
        self._create_right_panel()
        self._create_status_bar()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="设置", command=self._open_settings)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self._on_close)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="API 文档", command=self._open_docs)
        help_menu.add_command(label="关于", command=self._show_about)

    def _create_main_layout(self):
        """创建主布局"""
        # 主容器
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 左侧面板（固定宽度）
        self.left_panel = ttk.Frame(self.main_frame, width=280)
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        self.left_panel.pack_propagate(False)

        # 右侧面板（可伸缩）
        self.right_panel = ttk.Frame(self.main_frame)
        self.right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _create_left_panel(self):
        """创建左侧面板 - 使用 grid 布局固定每个功能块的位置"""
        # 使用 grid 布局管理器，每个功能块占固定行
        # 行0: API 配置
        # 行1: 任务类型
        # 行2: 模型选择（内容根据任务类型变化）
        # 行3: 生成参数（内容根据任务类型变化）
        # 行4: 开始生成按钮
        # 行5: 取消按钮
        # 行6: 打开输出目录

        self.left_panel.columnconfigure(0, weight=1)

        # ========== 行0: API Key 配置 ==========
        api_frame = ttk.LabelFrame(self.left_panel, text="API 配置", padding=10)
        api_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=(5, 10))

        ttk.Label(api_frame, text="API Key:").pack(anchor=tk.W)
        self.api_key_var = tk.StringVar(value=self.config.get_api_key())
        self.api_key_entry = ttk.Entry(api_frame, textvariable=self.api_key_var, show="*")
        self.api_key_entry.pack(fill=tk.X, pady=(0, 5))

        self.show_key_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            api_frame,
            text="显示 Key",
            variable=self.show_key_var,
            command=self._toggle_api_key_visibility
        ).pack(anchor=tk.W)

        # ========== 行1: 任务类型选择 ==========
        task_frame = ttk.LabelFrame(self.left_panel, text="任务类型", padding=10)
        task_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=(0, 10))

        self.task_type_var = tk.StringVar(value="video")
        ttk.Radiobutton(
            task_frame,
            text="🎬 视频生成",
            variable=self.task_type_var,
            value="video",
            command=self._on_task_type_change
        ).pack(anchor=tk.W)
        ttk.Radiobutton(
            task_frame,
            text="🖼️ 图片生成",
            variable=self.task_type_var,
            value="image",
            command=self._on_task_type_change
        ).pack(anchor=tk.W)

        # ========== 行2: 模型选择（固定位置，内容变化） ==========
        self.model_frame = ttk.LabelFrame(self.left_panel, text="模型选择", padding=10)
        self.model_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=(0, 10))

        # 视频模型选项
        self.video_model_var = tk.StringVar()
        self.video_model_widgets = []
        for model in Config.VIDEO_MODELS:
            rb = ttk.Radiobutton(
                self.model_frame,
                text=model["name"],
                variable=self.video_model_var,
                value=model["id"]
            )
            self.video_model_widgets.append(rb)
        self.video_model_var.set(Config.VIDEO_MODELS[0]["id"])

        # 图片模型选项
        self.image_model_var = tk.StringVar()
        self.image_model_widgets = []
        for model in Config.IMAGE_MODELS:
            rb = ttk.Radiobutton(
                self.model_frame,
                text=model["name"],
                variable=self.image_model_var,
                value=model["id"]
            )
            self.image_model_widgets.append(rb)
        self.image_model_var.set(Config.IMAGE_MODELS[0]["id"])

        # 默认显示视频模型
        for widget in self.video_model_widgets:
            widget.pack(anchor=tk.W)

        # ========== 行3: 生成参数（固定位置，内容变化） ==========
        self.params_frame = ttk.LabelFrame(self.left_panel, text="生成参数", padding=10)
        self.params_frame.grid(row=3, column=0, sticky="ew", padx=5, pady=(0, 10))

        # 视频参数控件
        self.video_params_widgets = []

        lbl = ttk.Label(self.params_frame, text="视频尺寸:")
        lbl.pack(anchor=tk.W)
        self.video_params_widgets.append(lbl)

        self.size_var = tk.StringVar(value="1152x768")
        combo = ttk.Combobox(
            self.params_frame,
            textvariable=self.size_var,
            values=["1280x720", "1152x768", "768x1152", "720x1280"],
            state="readonly"
        )
        combo.pack(fill=tk.X, pady=(0, 5))
        self.video_params_widgets.append(combo)

        lbl = ttk.Label(self.params_frame, text="时长:")
        lbl.pack(anchor=tk.W)
        self.video_params_widgets.append(lbl)

        self.duration_var = tk.StringVar(value="121 (约5秒)")
        combo = ttk.Combobox(
            self.params_frame,
            textvariable=self.duration_var,
            values=[
                "81 (约3秒)", "121 (约5秒)", "161 (约7秒)",
                "241 (约10秒)", "321 (约13秒)", "441 (约18秒)"
            ],
            state="readonly"
        )
        combo.pack(fill=tk.X, pady=(0, 5))
        self.video_params_widgets.append(combo)

        lbl = ttk.Label(self.params_frame, text="帧率:")
        lbl.pack(anchor=tk.W)
        self.video_params_widgets.append(lbl)

        self.fps_var = tk.StringVar(value="24")
        combo = ttk.Combobox(
            self.params_frame,
            textvariable=self.fps_var,
            values=["24", "30", "60"],
            state="readonly"
        )
        combo.pack(fill=tk.X)
        self.video_params_widgets.append(combo)

        # 图片参数控件
        self.image_params_widgets = []

        lbl = ttk.Label(self.params_frame, text="图片尺寸:")
        lbl.pack(anchor=tk.W)
        self.image_params_widgets.append(lbl)

        self.image_size_var = tk.StringVar(value="1024x1024")
        combo = ttk.Combobox(
            self.params_frame,
            textvariable=self.image_size_var,
            values=[
                "1024x1024", "1024x768", "768x1024",
                "1280x720", "720x1280", "1920x1080", "1080x1920"
            ],
            state="readonly"
        )
        combo.pack(fill=tk.X, pady=(0, 5))
        self.image_params_widgets.append(combo)

        # 默认显示视频参数
        for widget in self.video_params_widgets:
            widget.pack(anchor=tk.W, fill=tk.X)

        # ========== 行4: 开始生成按钮 ==========
        self.generate_btn = ttk.Button(
            self.left_panel,
            text="🚀 开始生成",
            command=self._start_generation
        )
        self.generate_btn.grid(row=4, column=0, sticky="ew", padx=5, pady=(10, 5))

        # ========== 行5: 取消按钮 ==========
        self.cancel_btn = ttk.Button(
            self.left_panel,
            text="⏹ 取消",
            command=self._cancel_generation,
            state=tk.DISABLED
        )
        self.cancel_btn.grid(row=5, column=0, sticky="ew", padx=5, pady=(0, 5))

        # ========== 行6: 打开输出目录 ==========
        history_btn = ttk.Button(
            self.left_panel,
            text="📋 打开输出目录",
            command=self._open_output_dir
        )
        history_btn.grid(row=6, column=0, sticky="ew", padx=5, pady=(0, 5))

    def _create_right_panel(self):
        """创建右侧面板 - 主操作区"""
        # 使用 Notebook 创建标签页
        self.notebook = ttk.Notebook(self.right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # ========== 视频生成标签页 ==========
        self.video_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.video_tab, text="🎬 视频生成")
        self._create_video_tab()

        # ========== 图片生成标签页 ==========
        self.image_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.image_tab, text="🖼️ 图片生成")
        self._create_image_tab()

        # ========== 任务日志标签页 ==========
        self.log_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.log_tab, text="📋 任务日志")
        self._create_log_tab()

    def _create_video_tab(self):
        """创建视频生成标签页"""
        # 提示词输入
        prompt_frame = ttk.LabelFrame(self.video_tab, text="提示词", padding=10)
        prompt_frame.pack(fill=tk.X, padx=10, pady=(10, 5))

        self.video_prompt_text = scrolledtext.ScrolledText(
            prompt_frame,
            height=4,
            wrap=tk.WORD
        )
        self.video_prompt_text.pack(fill=tk.X)
        self.video_prompt_text.insert("1.0", "A cat walking on the beach at sunset, soft ocean waves, warm golden lighting")

        # 参考图输入
        image_frame = ttk.LabelFrame(self.video_tab, text="参考图（图生视频/多图视频，可选）", padding=10)
        image_frame.pack(fill=tk.X, padx=10, pady=5)

        self.video_image_var = tk.StringVar()
        ttk.Entry(image_frame, textvariable=self.video_image_var).pack(fill=tk.X, pady=(0, 5))

        # 图床说明
        tips_frame = ttk.Frame(image_frame)
        tips_frame.pack(fill=tk.X)

        ttk.Label(
            tips_frame,
            text="⚠️ 请输入图片的【直接链接】（以 .jpg/.png/.webp 结尾）",
            foreground="red",
            justify=tk.LEFT
        ).pack(anchor=tk.W)

        ttk.Label(
            tips_frame,
            text="📌 多张图片请用英文分号 ; 分隔",
            foreground="red",
            justify=tk.LEFT
        ).pack(anchor=tk.W)

        ttk.Label(
            tips_frame,
            text="示例: https://xxx/1.png;https://xxx/2.png",
            foreground="gray",
            justify=tk.LEFT
        ).pack(anchor=tk.W, padx=(10, 0))

        ttk.Label(
            tips_frame,
            text="📌 推荐图床（免费）：",
            foreground="gray",
            justify=tk.LEFT
        ).pack(anchor=tk.W, pady=(5, 0))

        links_frame = ttk.Frame(tips_frame)
        links_frame.pack(fill=tk.X, padx=(10, 0))

        ttk.Label(links_frame, text="• ", foreground="gray").pack(side=tk.LEFT)
        link1 = ttk.Label(links_frame, text="Postimages", foreground="blue", cursor="hand2")
        link1.pack(side=tk.LEFT)
        link1.bind("<Button-1>", lambda e: webbrowser.open("https://postimages.org"))
        ttk.Label(links_frame, text=" - 上传后复制 Direct link", foreground="gray").pack(side=tk.LEFT)

        links_frame2 = ttk.Frame(tips_frame)
        links_frame2.pack(fill=tk.X, padx=(10, 0))

        ttk.Label(links_frame2, text="• ", foreground="gray").pack(side=tk.LEFT)
        link2 = ttk.Label(links_frame2, text="SM.MS", foreground="blue", cursor="hand2")
        link2.pack(side=tk.LEFT)
        link2.bind("<Button-1>", lambda e: webbrowser.open("https://sm.ms"))
        ttk.Label(links_frame2, text=" - 上传后复制图片链接", foreground="gray").pack(side=tk.LEFT)

        ttk.Label(
            tips_frame,
            text="❌ 错误: https://postimages.org/xxx（网页链接）",
            foreground="gray",
            justify=tk.LEFT
        ).pack(anchor=tk.W, pady=(5, 0))

        ttk.Label(
            tips_frame,
            text="✅ 正确: https://i.postimg.cc/xxx/image.png",
            foreground="gray",
            justify=tk.LEFT
        ).pack(anchor=tk.W)

        # 负向提示词
        negative_frame = ttk.LabelFrame(self.video_tab, text="负向提示词（可选）", padding=10)
        negative_frame.pack(fill=tk.X, padx=10, pady=5)

        self.video_negative_var = tk.StringVar()
        ttk.Entry(negative_frame, textvariable=self.video_negative_var).pack(fill=tk.X)
        self.video_negative_var.set("blurry, low quality, watermark, text")

        # 结果预览区
        preview_frame = ttk.LabelFrame(self.video_tab, text="生成结果", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.video_result_frame = ttk.Frame(preview_frame)
        self.video_result_frame.pack(fill=tk.BOTH, expand=True)

        self.video_result_label = ttk.Label(
            self.video_result_frame,
            text="等待生成...",
            foreground="gray"
        )
        self.video_result_label.pack(expand=True)

        # 进度条
        self.video_progress = ttk.Progressbar(
            self.video_tab,
            mode='determinate'
        )
        self.video_progress.pack(fill=tk.X, padx=10, pady=(0, 5))

        # 结果按钮
        btn_frame = ttk.Frame(self.video_tab)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.video_view_btn = ttk.Button(
            btn_frame,
            text="👁️ 查看结果",
            command=self._view_video_result,
            state=tk.DISABLED
        )
        self.video_view_btn.pack(side=tk.LEFT, padx=(0, 5))

        self.video_download_btn = ttk.Button(
            btn_frame,
            text="💾 保存视频",
            command=self._save_video_result,
            state=tk.DISABLED
        )
        self.video_download_btn.pack(side=tk.LEFT)

        self.video_url_label = ttk.Label(
            btn_frame,
            text="",
            foreground="blue",
            cursor="hand2"
        )
        self.video_url_label.pack(side=tk.RIGHT)

    def _create_image_tab(self):
        """创建图片生成标签页"""
        # 提示词输入
        prompt_frame = ttk.LabelFrame(self.image_tab, text="提示词", padding=10)
        prompt_frame.pack(fill=tk.X, padx=10, pady=(10, 5))

        self.image_prompt_text = scrolledtext.ScrolledText(
            prompt_frame,
            height=3,
            wrap=tk.WORD
        )
        self.image_prompt_text.pack(fill=tk.X)
        self.image_prompt_text.insert("1.0", "A clean product photo of a glass cube on a white studio background, soft shadows, high detail")

        # 参考图输入（图生图/多图合成）
        image_ref_frame = ttk.LabelFrame(self.image_tab, text="参考图（图生图/多图合成，可选）", padding=10)
        image_ref_frame.pack(fill=tk.X, padx=10, pady=5)

        # 图片状态显示
        self.image_refs_var = tk.StringVar()
        self.image_refs_text = scrolledtext.ScrolledText(
            image_ref_frame,
            height=3,
            wrap=tk.WORD,
            state=tk.NORMAL
        )
        self.image_refs_text.pack(fill=tk.X, pady=(0, 5))
        self.image_refs_text.insert("1.0", "点击下方按钮添加本地图片")

        # 文件选择按钮
        file_btn_frame = ttk.Frame(image_ref_frame)
        file_btn_frame.pack(fill=tk.X)

        ttk.Button(
            file_btn_frame,
            text="📁 添加本地图片",
            command=self._add_local_image
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            file_btn_frame,
            text="🗑️ 清空图片",
            command=self._clear_image_refs
        ).pack(side=tk.LEFT)

        ttk.Label(
            image_ref_frame,
            text="支持: 公网URL 或 本地文件（自动转Base64）",
            foreground="gray"
        ).pack(anchor=tk.W, pady=(5, 0))

        # 结果预览区
        preview_frame = ttk.LabelFrame(self.image_tab, text="生成结果", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.image_result_frame = ttk.Frame(preview_frame)
        self.image_result_frame.pack(fill=tk.BOTH, expand=True)

        self.image_result_label = ttk.Label(
            self.image_result_frame,
            text="等待生成...",
            foreground="gray"
        )
        self.image_result_label.pack(expand=True)

        # 进度条
        self.image_progress = ttk.Progressbar(
            self.image_tab,
            mode='determinate'
        )
        self.image_progress.pack(fill=tk.X, padx=10, pady=(0, 5))

        # 结果按钮
        btn_frame = ttk.Frame(self.image_tab)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.image_view_btn = ttk.Button(
            btn_frame,
            text="👁️ 查看结果",
            command=self._view_image_result,
            state=tk.DISABLED
        )
        self.image_view_btn.pack(side=tk.LEFT, padx=(0, 5))

        self.image_save_btn = ttk.Button(
            btn_frame,
            text="💾 保存图片",
            command=self._save_image_result,
            state=tk.DISABLED
        )
        self.image_save_btn.pack(side=tk.LEFT)

        self.image_url_label = ttk.Label(
            btn_frame,
            text="",
            foreground="blue",
            cursor="hand2"
        )
        self.image_url_label.pack(side=tk.RIGHT)

    def _create_log_tab(self):
        """创建日志标签页"""
        self.log_text = scrolledtext.ScrolledText(
            self.log_tab,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 清除按钮
        ttk.Button(
            self.log_tab,
            text="清除日志",
            command=self._clear_log
        ).pack(pady=(0, 10))

    def _create_status_bar(self):
        """创建状态栏"""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_label = ttk.Label(
            self.status_bar,
            text="就绪",
            relief=tk.SUNKEN
        )
        self.status_label.pack(fill=tk.X, padx=5, pady=2)

    # ==================== 事件处理 ====================

    def _toggle_api_key_visibility(self):
        """切换 API Key 显示/隐藏"""
        if self.show_key_var.get():
            self.api_key_entry.config(show="")
        else:
            self.api_key_entry.config(show="*")

    def _on_task_type_change(self):
        """任务类型改变 - 只改变内容，不移动位置"""
        task_type = self.task_type_var.get()

        # 隐藏所有 widgets
        for widget in self.video_model_widgets:
            widget.pack_forget()
        for widget in self.image_model_widgets:
            widget.pack_forget()
        for widget in self.video_params_widgets:
            widget.pack_forget()
        for widget in self.image_params_widgets:
            widget.pack_forget()

        if task_type == "video":
            # 显示视频模型选项
            self.model_frame.configure(text="视频模型")
            for widget in self.video_model_widgets:
                widget.pack(anchor=tk.W)

            # 显示视频参数
            self.params_frame.configure(text="生成参数")
            for widget in self.video_params_widgets:
                widget.pack(anchor=tk.W, fill=tk.X)

            self.notebook.select(0)
        else:
            # 显示图片模型选项
            self.model_frame.configure(text="图片模型")
            for widget in self.image_model_widgets:
                widget.pack(anchor=tk.W)

            # 显示图片参数
            self.params_frame.configure(text="生成参数")
            for widget in self.image_params_widgets:
                widget.pack(anchor=tk.W, fill=tk.X)

            self.notebook.select(1)

    def _add_local_image(self):
        """添加本地图片（转换为Base64，存储在内存中）"""
        import base64

        # 如果还没有初始化图片存储列表，则创建
        if not hasattr(self, '_local_images'):
            self._local_images = []

        filetypes = [
            ("图片文件", "*.jpg *.jpeg *.png *.webp"),
            ("所有文件", "*.*")
        ]
        filenames = filedialog.askopenfilenames(filetypes=filetypes)

        for filepath in filenames:
            try:
                # 检查文件大小（限制 5MB）
                file_size = os.path.getsize(filepath)
                if file_size > 5 * 1024 * 1024:
                    messagebox.showwarning("警告", f"图片 {os.path.basename(filepath)} 太大（超过5MB），请压缩后重试")
                    continue

                # 读取文件并转换为Base64
                with open(filepath, 'rb') as f:
                    image_data = f.read()

                # 根据扩展名确定MIME类型
                ext = os.path.splitext(filepath)[1].lower()
                mime_map = {
                    '.jpg': 'image/jpeg',
                    '.jpeg': 'image/jpeg',
                    '.png': 'image/png',
                    '.webp': 'image/webp'
                }
                mime_type = mime_map.get(ext, 'image/png')

                # 转换为Data URI
                b64_data = base64.b64encode(image_data).decode('utf-8')
                data_uri = f"data:{mime_type};base64,{b64_data}"

                # 存储到列表中
                self._local_images.append(data_uri)

                # 更新输入框显示（只显示文件名和序号）
                self._update_image_refs_display()

                self._log(f"已添加图片: {os.path.basename(filepath)} ({len(self._local_images)}张)")
            except Exception as e:
                messagebox.showerror("错误", f"读取图片失败:\n{str(e)}")

    def _update_image_refs_display(self):
        """更新图片引用显示（只显示摘要信息）"""
        if not hasattr(self, '_local_images'):
            self._local_images = []

        self.image_refs_text.delete("1.0", tk.END)

        if self._local_images:
            for i, uri in enumerate(self._local_images, 1):
                # 只显示前50个字符作为预览
                preview = uri[:50] + "..." if len(uri) > 50 else uri
                self.image_refs_text.insert(tk.END, f"[图片{i}] {preview}\n")
            self.image_refs_text.insert(tk.END, f"\n共 {len(self._local_images)} 张本地图片")
        else:
            self.image_refs_text.insert("1.0", "点击下方按钮添加本地图片")

    def _clear_image_refs(self):
        """清空参考图"""
        if hasattr(self, '_local_images'):
            self._local_images = []
        self.image_refs_text.delete("1.0", tk.END)
        self.image_refs_text.insert("1.0", "点击下方按钮添加本地图片")
        self._log("已清空参考图")

    def _open_settings(self):
        """打开设置对话框"""
        SettingsDialog(self.root, self.config)

    def _open_docs(self):
        """打开 API 文档"""
        webbrowser.open("https://agnes-ai.com")

    def _show_about(self):
        """显示关于对话框"""
        messagebox.showinfo(
            "关于",
            "Agnes Video Generator v1.0\n\n"
            "基于 Agnes-Video-V2.0 的图形界面视频生成工具\n\n"
            "功能特性:\n"
            "• 文生视频\n"
            "• 图生视频\n"
            "• 图片生成\n"
            "• 实时进度显示"
        )

    def _open_output_dir(self):
        """打开输出目录"""
        output_dir = self.config.get("output_dir") or os.path.expanduser("~")

        if platform.system() == 'Windows':
            os.startfile(output_dir)
        elif platform.system() == 'Darwin':
            subprocess.run(['open', output_dir])
        else:
            subprocess.run(['xdg-open', output_dir])

    def _clear_log(self):
        """清除日志"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _log(self, message: str):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    # ==================== 生成逻辑 ====================

    def _start_generation(self):
        """开始生成"""
        with self._lock:
            if self.is_generating:
                return

            api_key = self.api_key_var.get().strip()
            if not api_key:
                messagebox.showwarning("警告", "请先设置 API Key！")
                self._open_settings()
                return

            # 保存 API Key
            self.config.set_api_key(api_key)
            self.config.save()

            # 禁用按钮
            self.is_generating = True
            self.generate_btn.config(state=tk.DISABLED)
            self.cancel_btn.config(state=tk.NORMAL)

        # 根据任务类型启动生成（在锁外启动线程）
        task_type = self.task_type_var.get()
        if task_type == "video":
            threading.Thread(target=self._generate_video, daemon=True).start()
        else:
            threading.Thread(target=self._generate_image, daemon=True).start()

    def _cancel_generation(self):
        """取消生成"""
        self.is_generating = False
        self.generate_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        self._log("用户取消了生成任务")
        self.status_label.config(text="已取消")

    def _parse_size(self, size_str: str) -> tuple:
        """解析尺寸字符串"""
        parts = size_str.split("x")
        return int(parts[0]), int(parts[1])

    def _parse_frames(self, duration_str: str) -> int:
        """解析帧数"""
        return int(duration_str.split(" ")[0])

    def _generate_video(self):
        """生成视频"""
        try:
            # 获取参数
            api_key = self.api_key_var.get().strip()
            model = self.video_model_var.get()
            prompt = self.video_prompt_text.get("1.0", tk.END).strip()
            image_url = self.video_image_var.get().strip()
            negative = self.video_negative_var.get().strip()
            width, height = self._parse_size(self.size_var.get())
            frames = self._parse_frames(self.duration_var.get())
            fps = int(self.fps_var.get())

            if not prompt:
                messagebox.showwarning("警告", "请输入提示词！")
                return

            self._log(f"开始生成视频...")
            self._log(f"模型: {model}")
            self._log(f"分辨率: {width}x{height}, 帧数: {frames}, 帧率: {fps}")
            self._log(f"API 地址: {self.config.get('api_base')}")
            if image_url:
                self._log(f"参考图 URL: {image_url}")

            # 创建客户端
            client = AgnesClient(api_key, self.config.get("api_base"))

            # 创建任务
            self.root.after(0, lambda: self.status_label.config(text="正在创建任务..."))
            self._log("正在发送请求到服务器...")

            result = client.create_video_task(
                prompt=prompt,
                model=model,
                image_url=image_url if image_url else None,
                width=width,
                height=height,
                num_frames=frames,
                frame_rate=fps,
                negative_prompt=negative if negative else None
            )


            video_id = result.get("video_id")
            task_id = result.get("task_id")

            if not video_id:
                raise Exception(f"未获取到 video_id，服务器返回: {result}")

            self._log(f"任务创建成功！Video ID: {video_id}")

            # 轮询等待完成
            self.root.after(0, lambda: self.status_label.config(text="正在生成视频..."))

            def on_progress(status, progress, result):
                if self.is_generating:
                    self.root.after(0, lambda: self._update_video_progress(progress, status))

            final_result = client.wait_for_completion(
                video_id,
                poll_interval=self.config.get("poll_interval"),
                callback=on_progress
            )

            # 获取结果 URL
            video_url = final_result.get("remixed_from_video_id")
            self.current_task = {
                "type": "video",
                "url": video_url,
                "result": final_result
            }

            # 更新 UI
            self.root.after(0, lambda: self._on_video_complete(video_url))

        except requests.exceptions.ConnectionError:
            error_msg = "无法连接到服务器，请检查网络连接"
            self._log(f"错误: {error_msg}")
            self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
        except requests.exceptions.HTTPError as e:
            # 临时显示详细错误信息用于调试
            try:
                error_detail = e.response.json()
            except:
                error_detail = e.response.text
            error_msg = f"HTTP 错误: {e.response.status_code}\n\n详细信息:\n{error_detail}"
            self._log(f"错误: HTTP {e.response.status_code}")
            self._log(f"详细信息: {error_detail}")
            self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
        except Exception as e:
            error_msg = f"生成失败: {str(e)}"
            self._log(f"错误: {error_msg}")
            self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
        finally:
            self.root.after(0, self._reset_ui)

    def _update_video_progress(self, progress: int, status: str):
        """更新视频进度"""
        self.video_progress["value"] = progress
        self.status_label.config(text=f"生成中... {progress}% ({status})")
        self._log(f"进度更新: {progress}% - {status}")

    def _on_video_complete(self, video_url: str):
        """视频生成完成"""
        self.video_progress["value"] = 100
        self.video_result_label.config(
            text="✅ 视频生成完成！\n点击下方按钮查看或保存",
            foreground="green"
        )
        self.video_view_btn.config(state=tk.NORMAL)
        self.video_download_btn.config(state=tk.NORMAL)
        self.video_url_label.config(text="🔗 复制链接", foreground="blue")
        self.video_url_label.bind("<Button-1>", lambda e: self._copy_url(video_url))
        self.status_label.config(text="视频生成完成！")
        self._log(f"视频 URL: {video_url}")

    def _view_video_result(self):
        """查看视频结果"""
        if self.current_task and self.current_task.get("url"):
            url = self.current_task["url"]
            # 在浏览器中打开视频
            webbrowser.open(url)

    def _save_video_result(self):
        """保存视频"""
        if not self.current_task or not self.current_task.get("url"):
            return

        url = self.current_task["url"]
        filetypes = [("MP4 视频", "*.mp4")]
        filename = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=filetypes,
            initialfile=f"agnes_video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        )

        if filename:
            try:
                self._log("正在下载视频...")
                self.status_label.config(text="正在下载视频...")
                response = requests.get(url, stream=True)
                response.raise_for_status()

                with open(filename, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)

                self._log(f"视频已保存到: {filename}")
                messagebox.showinfo("成功", f"视频已保存到:\n{filename}")
            except Exception as e:
                self._log(f"下载失败: {str(e)}")
                messagebox.showerror("错误", f"下载失败:\n{str(e)}")
            finally:
                self.status_label.config(text="就绪")

    def _copy_url(self, url: str):
        """复制 URL 到剪贴板"""
        self.root.clipboard_clear()
        self.root.clipboard_append(url)
        self._log("链接已复制到剪贴板")
        messagebox.showinfo("提示", "链接已复制到剪贴板")

    def _generate_image(self):
        """生成图片"""
        try:
            # 获取参数
            api_key = self.api_key_var.get().strip()
            model = self.image_model_var.get()
            prompt = self.image_prompt_text.get("1.0", tk.END).strip()
            size = self.image_size_var.get() if hasattr(self, 'image_size_var') else self.size_var.get()

            # 获取参考图（优先使用本地图片）
            image_urls = None
            if hasattr(self, '_local_images') and self._local_images:
                # 使用本地图片的 Base64 数据
                image_urls = self._local_images.copy()
            else:
                # 尝试从输入框解析 URL
                refs_text = self.image_refs_text.get("1.0", tk.END).strip()
                if refs_text and "点击下方按钮" not in refs_text:
                    # 按换行分割多个URL
                    image_urls = [url.strip() for url in refs_text.split('\n') if url.strip() and url.strip().startswith('http')]

            if not prompt:
                messagebox.showwarning("警告", "请输入提示词！")
                return

            self._log(f"开始生成图片...")
            self._log(f"模型: {model}, 尺寸: {size}")
            if image_urls:
                self._log(f"参考图数量: {len(image_urls)}")

            # 创建客户端
            client = AgnesClient(api_key, self.config.get("api_base"))

            # 更新状态
            self.root.after(0, lambda: self.status_label.config(text="正在生成图片..."))
            self.root.after(0, lambda: self.image_progress.config(mode='indeterminate'))
            self.root.after(0, lambda: self.image_progress.start(10))

            # 调用API（同步接口）
            result = client.generate_image(
                prompt=prompt,
                model=model,
                size=size,
                image_urls=image_urls
            )

            # 停止进度条
            self.root.after(0, lambda: self.image_progress.stop())
            self.root.after(0, lambda: self.image_progress.config(mode='determinate'))

            # 获取结果 URL
            image_url = client.get_image_url(result)

            if not image_url:
                raise Exception("未获取到图片URL")

            self.current_task = {
                "type": "image",
                "url": image_url,
                "result": result
            }

            self._log(f"图片生成成功！")

            # 更新 UI
            self.root.after(0, lambda: self._on_image_complete(image_url))

        except Exception as e:
            self._log(f"生成失败: {str(e)}")
            # 停止进度条
            self.root.after(0, lambda: self.image_progress.stop())
            self.root.after(0, lambda: self.image_progress.config(mode='determinate'))
            self.root.after(0, lambda: messagebox.showerror("错误", f"生成失败:\n{str(e)}"))
        finally:
            self.root.after(0, self._reset_ui)

    def _update_image_progress(self, progress: int, status: str):
        """更新图片进度"""
        self.image_progress["value"] = progress
        self.status_label.config(text=f"生成中... {progress}% ({status})")

    def _on_image_complete(self, image_url: str):
        """图片生成完成"""
        self.image_progress["value"] = 100
        self.image_result_label.config(
            text="✅ 图片生成完成！\n点击下方按钮查看或保存",
            foreground="green"
        )
        self.image_view_btn.config(state=tk.NORMAL)
        self.image_save_btn.config(state=tk.NORMAL)
        self.image_url_label.config(text="🔗 复制链接", foreground="blue")
        self.image_url_label.bind("<Button-1>", lambda e: self._copy_url(image_url))
        self.status_label.config(text="图片生成完成！")
        self._log(f"图片 URL: {image_url}")

    def _view_image_result(self):
        """查看图片结果"""
        if self.current_task and self.current_task.get("url"):
            webbrowser.open(self.current_task["url"])

    def _save_image_result(self):
        """保存图片"""
        if not self.current_task or not self.current_task.get("url"):
            return

        url = self.current_task["url"]
        filetypes = [("PNG 图片", "*.png"), ("JPEG 图片", "*.jpg")]
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=filetypes,
            initialfile=f"agnes_image_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        )

        if filename:
            try:
                self._log("正在下载图片...")
                response = requests.get(url)
                response.raise_for_status()

                img = Image.open(BytesIO(response.content))
                img.save(filename)

                self._log(f"图片已保存到: {filename}")
                messagebox.showinfo("成功", f"图片已保存到:\n{filename}")
            except Exception as e:
                self._log(f"下载失败: {str(e)}")
                messagebox.showerror("错误", f"下载失败:\n{str(e)}")

    def _reset_ui(self):
        """重置 UI 状态"""
        self.is_generating = False
        self.generate_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)

    def run(self):
        """运行应用"""
        self.root.mainloop()

    def _on_close(self):
        """关闭窗口"""
        if self.is_generating:
            if messagebox.askokcancel("确认", "正在生成中，确定要退出吗？"):
                self.is_generating = False
                self.root.destroy()
        else:
            self.root.destroy()
