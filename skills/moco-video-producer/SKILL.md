# MOCO Video Producer V12.2

🎬 **跨平台视频制作 Agent** - 支持用户自定义 API Key

---

## 🚀 快速开始

**触发词：**
- `XXX 视频`
- `XXX 行业视频`
- `产品视频`
- `做个视频`

---

## ⚙️ 首次配置

首次使用时，Agent 会自动引导您完成配置：

### 第 1 步：配置图片生成模型
- 模型：Doubao-Seedream-5.0-lite
- 输入 API Key
- 自动验证

### 第 2 步：配置视频生成模型
- 选择模型版本：
  - Doubao-Seedance-2.0（支持 3 张图/镜头）
  - Doubao-Seedance-1.5（支持 1 张图/镜头）
- 输入 API 接口和 Key
- 自动验证

### 第 3 步：开始制作
配置完成后，发送视频制作请求即可！

---

## 📋 完整流程

1. **检查配置** → 未配置则引导
2. **询问参考图来源** → 上传/生成
3. **生成/接收参考图** → 用户确认
4. **生成视频** → 严格串行控制
5. **交付成品** → 下载链接

---

## 🔧 配置管理

**配置文件位置：**
- WSL/Linux: `~/.config/moco-producer/config.json`
- Windows: `C:\Users\用户名\AppData\Roaming\moco-producer\config.json`
- ArkClaw: `/workspace/.moco-config/config.json`

**重置配置：**
```bash
# WSL/Linux
rm ~/.config/moco-producer/config.json

# Windows
del %APPDATA%\moco-producer\config.json

# ArkClaw
rm /workspace/.moco-config/config.json
```

---

## 📦 依赖

- `ai-drama-prompt-factory`（提示词工厂）

---

## 📝 版本历史

| 版本 | 发布日期 | 核心更新 |
|------|---------|---------|
| **V12.2** | 2026-04-01 | ⭐️ **跨平台配置管理**（用户自定义 API Key） |
| V12.1 | 2026-03-29 | SD2.0 提示词方法论集成 |
| V12.0 | 2026-03-28 | AI 短剧提示词工厂集成 |

---

_最后更新：2026-04-01_
