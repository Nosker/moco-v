# 🎬 MOCO Video Producer V12.2

**跨平台视频制作 Agent** - 支持用户自定义 API Key

---

## 🚀 快速安装

### 方法一：SkillHub 安装（推荐）

```bash
# 安装 github 技能（如果还没安装）
skillhub install github

# 克隆本仓库
git clone https://github.com/1750134638/moco-video-producer.git

# 运行安装脚本
cd moco-video-producer
python3 install.py
```

### 方法二：OpenClaw/ArkClaw 直接安装

```
/skill install https://github.com/1750134638/moco-video-producer
```

---

## 📋 使用流程

1. **需求确认** → 表格展示主题、时长、配音、人物、镜头数
2. **视频大纲** → 用户确认/修改
3. **分镜头脚本** → SD2.0 格式，8 镜头，用户确认/修改
4. **参考图来源** → 选择：AI 生成 / 上传图片（png 格式）
5. **视频生成** → 逐个镜头生成，每 30 秒汇报进度，超时 20 分钟
6. **合并视频** → ffmpeg 自动合并
7. **输出** → 3 个分镜头视频 + 1 个完整版视频下载链接

---

## ⚙️ 配置说明

首次运行会自动引导配置：

### 图片生成 API
- 模型：Doubao-Seedream-5.0-260128
- 需要火山引擎 ARK API Key

### 视频生成 API
- 模型：Doubao-Seedance-1.5-pro-251215
- 需要火山引擎 ARK API Key 和端点

### ffmpeg
- 通过 SkillHub 安装：`skillhub install ffmpeg-video-editor`

---

## 📝 使用示例

```
帮我做个红富士苹果视频，15 秒，陕西方言，人物年轻美女
```

**完整流程：**
1. ✅ 需求确认（15 秒 = 3 镜头×5 秒）
2. ✅ 视频大纲创作
3. ✅ 分镜头脚本（SD2.0 格式）
4. ✅ 参考图（AI 生成或上传）
5. ✅ 逐个镜头生成（每 30 秒汇报）
6. ✅ 合并为完整视频
7. ✅ 输出下载链接

---

## 🔧 配置文件

配置保存在：`~/.config/moco-producer/config.json`

**重置配置：**
```bash
rm ~/.config/moco-producer/config.json
```

---

## 📖 部署教程

https://dcn24pp8xq0e.feishu.cn/wiki/MLQvwdtW1iPkNfkgYqoc43UhnOc?from=from_copylink

---

## 📦 依赖

- Python 3.7+
- requests
- ffmpeg（通过 SkillHub 安装）

---

## 📄 许可证

MIT License

---

_最后更新：2026-04-01_
