#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MOCO Video Producer V12.2 - 配置管理模块
跨平台配置存储（WSL/Windows/ArkClaw）
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Any


class ConfigManager:
    """配置管理器 - 跨平台支持"""
    
    def __init__(self):
        self.config_dir = self._get_config_dir()
        self.config_file = self.config_dir / "config.json"
        self.config: Dict[str, Any] = {}
        
    def _get_config_dir(self) -> Path:
        """获取配置目录（跨平台兼容）"""
        # 检测运行环境
        if os.path.exists("/workspace"):
            # ArkClaw 云端环境
            return Path("/workspace/.moco-config")
        elif os.name == "nt":
            # Windows 本地环境
            appdata = os.getenv("APPDATA", str(Path.home() / "AppData" / "Roaming"))
            return Path(appdata) / "moco-producer"
        else:
            # WSL/Linux 环境
            return Path.home() / ".config" / "moco-producer"
    
    def load(self) -> Dict[str, Any]:
        """加载配置"""
        if not self.config_file.exists():
            return {}
        
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        except (json.JSONDecodeError, IOError):
            self.config = {}
        
        return self.config
    
    def save(self, config: Dict[str, Any]) -> bool:
        """保存配置"""
        try:
            # 确保目录存在
            self.config_dir.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.config = config
            return True
        except IOError as e:
            print(f"❌ 保存配置失败：{e}")
            return False
    
    def is_configured(self) -> bool:
        """检查是否已配置"""
        if not self.config:
            self.load()
        
        # 检查图片模型配置
        image_model = self.config.get("image_model", {})
        if not image_model.get("api_key") or not image_model.get("verified"):
            return False
        
        # 检查视频模型配置
        video_model = self.config.get("video_model", {})
        if not video_model.get("api_key") or not video_model.get("verified"):
            return False
        
        return True
    
    def get_image_model_config(self) -> Optional[Dict[str, Any]]:
        """获取图片模型配置"""
        if not self.config:
            self.load()
        return self.config.get("image_model")
    
    def get_video_model_config(self) -> Optional[Dict[str, Any]]:
        """获取视频模型配置"""
        if not self.config:
            self.load()
        return self.config.get("video_model")
    
    def clear_config(self) -> bool:
        """清空配置（重置）"""
        try:
            if self.config_file.exists():
                self.config_file.unlink()
            self.config = {}
            return True
        except IOError:
            return False


# 全局配置管理器实例
config_manager = ConfigManager()
