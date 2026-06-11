# -*- coding: utf-8 -*-
"""配置管理模块"""

import json
import os

class Config:
    """配置管理类"""

    # 默认配置
    DEFAULT_CONFIG = {
        "api_key": "",
        "api_base": "https://apihub.agnes-ai.com",
        "default_model": "agnes-video-v2.0",
        "default_width": 1152,
        "default_height": 768,
        "default_frames": 121,
        "default_fps": 24,
        "poll_interval": 5,
        "output_dir": ""
    }

    # 可用的视频模型
    VIDEO_MODELS = [
        {"id": "agnes-video-v2.0", "name": "Agnes Video V2.0 (推荐)"},
        {"id": "agnes-video-v1.5", "name": "Agnes Video V1.5"},
    ]

    # 可用的生图模型
    IMAGE_MODELS = [
        {"id": "agnes-image-2.0-flash", "name": "Agnes Image 2.0 Flash (推荐)"},
    ]

    # 可用的图片尺寸
    IMAGE_SIZES = [
        "1024x1024",
        "1024x768",
        "768x1024",
        "1280x720",
        "720x1280",
        "1920x1080",
        "1080x1920"
    ]

    def __init__(self):
        """初始化配置"""
        self.config_file = os.path.join(
            os.path.expanduser("~"),
            ".agnes_video_gui_config.json"
        )
        self.config = self.DEFAULT_CONFIG.copy()
        self.load()

    def load(self):
        """从文件加载配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                    self.config.update(saved_config)
            except Exception as e:
                print(f"加载配置失败: {e}")

    def save(self):
        """保存配置到文件"""
        try:
            # 确保配置目录存在
            config_dir = os.path.dirname(self.config_file)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)

            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except PermissionError:
            print(f"保存配置失败: 权限不足")
            return False
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False

    def get(self, key, default=None):
        """获取配置值"""
        return self.config.get(key, default)

    def set(self, key, value):
        """设置配置值"""
        self.config[key] = value

    def get_api_key(self):
        """获取 API Key"""
        # 优先从环境变量获取
        env_key = os.environ.get("AGNES_API_KEY")
        if env_key:
            return env_key
        return self.config.get("api_key", "")

    def set_api_key(self, api_key):
        """设置 API Key"""
        self.config["api_key"] = api_key
