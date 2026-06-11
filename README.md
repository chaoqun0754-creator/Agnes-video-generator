# Agnes Video GUI

基于 Agnes-Video-V2.0 和 Agnes-Image-2.0-Flash 的图形界面视频/图片生成工具

## ✨ 功能特性

### 视频生成
- ✅ **文生视频**：根据文本提示词直接生成视频
- ✅ **图生视频**：将单张图片动画化为动态视频
- ✅ **多图视频**：使用多张参考图片指导视频生成
- ✅ **关键帧动画**：在多个关键帧之间生成平滑过渡

### 图片生成
- ✅ **文生图**：根据文本提示词生成图片
- ✅ **图生图**：基于输入图片进行编辑、转换
- ✅ **多图合成**：将多张图片合成为一张新图片
- ✅ **本地图片支持**：支持上传本地图片（自动转 Base64）

### 界面特性
- ✅ 可视化操作界面
- ✅ API Key 配置管理（加密保存）
- ✅ 实时进度显示
- ✅ 结果预览和下载
- ✅ 多图床支持（Postimages、SM.MS）
- ✅ 一键打包成 .exe

## 📋 系统要求

- Windows 10/11
- Python 3.8+（运行源码时需要）
- 网络连接（调用 API）

## 🚀 快速开始

### 方式一：直接运行 EXE（推荐）

1. 确保已安装 Python 3.8+ 并添加到 PATH
2. 双击运行 `dist\AgnesVideoGenerator.exe`
3. 在设置中填入 API Key
4. 开始使用！

### 方式二：运行源码

```bash
# 1. 安装依赖
cd D:\agnes-video-gui
pip install -r requirements.txt

# 2. 运行程序
python main.py
```

### 方式三：自行打包

```bash
# 双击运行 build.bat
# 或手动打包：
pip install pyinstaller
pyinstaller --name "AgnesVideoGenerator" --windowed --onefile --clean main.py
```

打包完成后，`dist\AgnesVideoGenerator.exe` 即为可执行文件。

## 📖 使用说明

### 首次使用

1. 运行程序
2. 点击左上角 **文件 → 设置**
3. 填入你的 API Key
4. 点击 **保存**

### 视频生成

#### 文生视频
1. 选择 **🎬 视频生成** 标签页
2. 输入视频描述（提示词）
3. 设置视频参数（尺寸、时长、帧率）
4. 点击 **🚀 开始生成**
5. 等待生成完成

#### 图生视频
1. 准备一张公网可访问的图片 URL
2. 将 URL 粘贴到 **参考图** 输入框
3. 输入视频描述（建议描述图片中需要运动的部分）
4. 点击 **🚀 开始生成**

#### 多图视频
1. 准备多张公网可访问的图片 URL
2. 用英文分号 `;` 分隔多个 URL
   ```
   https://xxx/1.png;https://xxx/2.png
   ```
3. 输入视频描述（建议描述图片之间的关系）
4. 点击 **🚀 开始生成**

### 图片生成

#### 文生图
1. 选择 **🖼️ 图片生成** 标签页
2. 输入图片描述
3. 设置图片尺寸
4. 点击 **🚀 开始生成**

#### 图生图/多图合成
1. 点击 **📁 添加本地图片** 上传参考图
2. 输入编辑/合成描述
3. 点击 **🚀 开始生成**

## 🔗 图床推荐

视频生成功能需要使用**公网可访问的图片 URL**，推荐以下免费图床：

| 图床 | 网址 | 说明 |
|------|------|------|
| **Postimages** | https://postimages.org | 上传后复制 **Direct link** |
| **SM.MS** | https://sm.ms | 上传后复制图片链接 |

⚠️ **重要**：请复制**直接图片链接**（以 `.jpg`、`.png`、`.webp` 结尾），不要复制网页链接！

**正确示例**：
```
✅ https://i.postimg.cc/abc123/image.png
✅ https://sm.ms/image/abc123.png
```

**错误示例**：
```
❌ https://postimages.org/abc123 （这是网页链接）
❌ https://sm.ms/image/abc123   （这可能是网页链接）
```

## ⚙️ 配置文件

### API Key 保存位置

```
C:\Users\<用户名>\.agnes_video_gui_config.json
```

**文件内容示例**：
```json
{
  "api_key": "your_api_key_here",
  "api_base": "https://apihub.agnes-ai.com",
  "default_width": 1152,
  "default_height": 768,
  "default_frames": 121,
  "default_fps": 24,
  "poll_interval": 5,
  "output_dir": ""
}
```

⚠️ **安全提示**：API Key 以明文保存，请注意保护此文件！

## 📊 视频参数说明

### 时长控制

| 参数 | 说明 |
|------|------|
| `num_frames` | 视频帧数，必须 ≤ 441，且满足 8n+1 |
| `frame_rate` | 帧率，支持 1-60 |
| `seconds` | 时长 = num_frames / frame_rate |

### 常用时长

| 时长 | 参数 |
|------|------|
| ~3秒 | num_frames: 81, frame_rate: 24 |
| ~5秒 | num_frames: 121, frame_rate: 24 |
| ~10秒 | num_frames: 241, frame_rate: 24 |
| ~18秒 | num_frames: 441, frame_rate: 24 |

### 推荐参数

| 场景 | 推荐设置 |
|------|----------|
| 标准视频 | width: 1152, height: 768, frames: 121, fps: 24 |
| 短视频 | frames: 81 或 121, fps: 24 |
| 更长视频 | 增加 frames 或降低 fps |
| 更流畅 | 使用 fps: 24 或 30 |

## 🎯 Prompt 最佳实践

### 文生视频

推荐结构：`[主体] + [动作] + [场景] + [镜头运动] + [光照] + [风格]`

示例：
```
A young astronaut walking across a red desert planet, dust blowing in the wind, 
slow cinematic tracking shot, dramatic sunset lighting, realistic sci-fi style
```

### 图生视频

描述需要运动的部分，同时说明需要保持稳定的元素：
```
Animate the character with subtle breathing motion, hair moving gently in the wind, 
background lights flickering softly, while keeping the face and outfit consistent
```

### 多图视频

描述图片之间的关系和过渡方式：
```
Use the first image as the starting scene and the second image as the target scene. 
Create a smooth transformation with consistent lighting, natural motion
```

## 🐛 常见问题

### Q: 提示 "HTTP 错误: 400"？

A: 请求参数错误，请检查：
- 图片 URL 是否为直接链接（以 .jpg/.png 结尾）
- 提示词是否为空
- 视频参数是否有效

### Q: 图生视频提示 "cannot identify image file"？

A: 图片 URL 有问题，请确保：
- 使用的是**直接图片链接**，不是网页链接
- 图片格式为 JPG、PNG 或 WebP
- 图片可公网访问

### Q: 本地图片添加后程序崩溃？

A: 图片可能太大，请确保图片小于 5MB，或压缩后重试。

### Q: 打包失败？

A: 确保已安装所有依赖：
```bash
pip install -r requirements.txt
pip install pyinstaller
```

### Q: 无法连接 API？

A: 检查：
- 网络连接是否正常
- API Key 是否正确
- API 地址是否正确（默认：https://apihub.agnes-ai.com）

## 📁 项目结构

```
agnes-video-gui/
├── main.py                 # 主程序入口
├── requirements.txt        # 依赖列表
├── build.bat              # 打包脚本
├── README.md              # 使用说明
├── api/
│   ├── __init__.py
│   └── client.py          # API 客户端
├── ui/
│   ├── __init__.py
│   ├── main_window.py     # 主窗口界面
│   ├── settings_dialog.py # 设置对话框
│   └── preview_window.py  # 图片预览窗口
└── utils/
    ├── __init__.py
    └── config.py          # 配置管理
```

## 📄 License

MIT
