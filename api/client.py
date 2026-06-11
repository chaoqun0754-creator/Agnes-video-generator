# -*- coding: utf-8 -*-
"""Agnes API 客户端模块"""

import requests
import time
from typing import Optional, Callable

class AgnesClient:
    """Agnes API 客户端"""

    # 任务状态
    STATUS_QUEUED = "queued"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_FAILED = "failed"

    def __init__(self, api_key: str, api_base: str = "https://apihub.agnes-ai.com"):
        """
        初始化客户端

        Args:
            api_key: API 密钥
            api_base: API 基础地址
        """
        self.api_key = api_key
        self.api_base = api_base.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })

    def create_video_task(
        self,
        prompt: str,
        model: str = "agnes-video-v2.0",
        image_url: Optional[str] = None,
        width: int = 1152,
        height: int = 768,
        num_frames: int = 121,
        frame_rate: int = 24,
        negative_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        mode: Optional[str] = None,
        extra_images: Optional[list] = None
    ) -> dict:
        """
        创建视频生成任务

        Args:
            prompt: 视频描述
            model: 模型名称
            image_url: 图片 URL（图生视频）
            width: 视频宽度
            height: 视频高度
            num_frames: 帧数
            frame_rate: 帧率
            negative_prompt: 负向提示词
            seed: 随机种子
            mode: 生成模式
            extra_images: 额外图片列表（多图/关键帧）

        Returns:
            任务信息字典
        """
        endpoint = f"{self.api_base}/v1/videos"

        # 构建请求体
        body = {
            "model": model,
            "prompt": prompt,
            "width": width,
            "height": height,
            "num_frames": num_frames,
            "frame_rate": frame_rate
        }

        # 添加可选参数
        if image_url:
            # 检查是否包含多个 URL（用 ";" 分割）
            if ";" in image_url:
                # 多图模式：使用 extra_body.image 数组格式
                image_urls = [url.strip() for url in image_url.split(";") if url.strip()]
                if "extra_body" not in body:
                    body["extra_body"] = {}
                body["extra_body"]["image"] = image_urls
            else:
                # 单图模式：使用顶层 image 字符串格式
                body["image"] = image_url

        if negative_prompt:
            body["negative_prompt"] = negative_prompt

        if seed is not None:
            body["seed"] = seed

        if extra_images:
            if "extra_body" not in body:
                body["extra_body"] = {}
            body["extra_body"]["image"] = extra_images
            if mode:
                body["extra_body"]["mode"] = mode

        # 发送请求
        response = self.session.post(endpoint, json=body)
        response.raise_for_status()
        return response.json()

    def query_video_status(self, video_id: str) -> dict:
        """
        查询视频状态

        Args:
            video_id: 视频 ID

        Returns:
            视频状态信息
        """
        endpoint = f"{self.api_base}/agnesapi"
        params = {"video_id": video_id}

        response = self.session.get(endpoint, params=params)
        response.raise_for_status()
        return response.json()

    def wait_for_completion(
        self,
        video_id: str,
        poll_interval: int = 5,
        callback: Optional[Callable] = None
    ) -> dict:
        """
        等待任务完成

        Args:
            video_id: 视频 ID
            poll_interval: 轮询间隔（秒）
            callback: 状态更新回调函数

        Returns:
            最终结果
        """
        while True:
            time.sleep(poll_interval)

            result = self.query_video_status(video_id)
            status = result.get("status")
            progress = result.get("progress", 0)

            # 调用回调函数
            if callback:
                callback(status, progress, result)

            # 检查是否完成
            if status == self.STATUS_COMPLETED:
                return result
            elif status == self.STATUS_FAILED:
                error_msg = result.get("error", {}).get("message", "未知错误")
                raise Exception(f"视频生成失败: {error_msg}")

    def generate_image(
        self,
        prompt: str,
        model: str = "agnes-image-2.0-flash",
        size: str = "1024x1024",
        image_urls: Optional[list] = None,
        response_format: str = "url"
    ) -> dict:
        """
        生成图片（同步接口）

        Args:
            prompt: 图片描述
            model: 模型名称
            size: 输出尺寸，如 "1024x768", "1024x1024", "768x1024"
            image_urls: 输入图片URL列表（图生图时使用）
            response_format: 输出格式，"url" 或 "b64_json"

        Returns:
            包含图片URL或Base64的响应
        """
        endpoint = f"{self.api_base}/v1/images/generations"

        body = {
            "model": model,
            "prompt": prompt,
            "size": size,
            "extra_body": {
                "response_format": response_format
            }
        }

        # 图生图/多图合成时添加图片
        if image_urls:
            body["extra_body"]["image"] = image_urls

        # 发送请求
        response = self.session.post(endpoint, json=body)
        response.raise_for_status()
        return response.json()

    def get_image_url(self, result: dict) -> Optional[str]:
        """
        从响应中提取图片 URL

        Args:
            result: generate_image 返回的结果

        Returns:
            图片 URL 或 None
        """
        data = result.get("data", [])
        if data and len(data) > 0:
            return data[0].get("url")
        return None

    def get_image_base64(self, result: dict) -> Optional[str]:
        """
        从响应中提取 Base64 图片数据

        Args:
            result: generate_image 返回的结果

        Returns:
            Base64 数据或 None
        """
        data = result.get("data", [])
        if data and len(data) > 0:
            return data[0].get("b64_json")
        return None
