#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MOCO Video Producer V12.2 - API 验证模块
测试 API Key 是否有效
"""

import requests
from typing import Tuple, Optional


class APIVerifier:
    """API 验证器"""
    
    # 即梦 AI 图片生成测试参数
    IMAGE_TEST_PAYLOAD = {
        "model": "doubao-seedream-5-0-lite",
        "prompt": "a simple test image, white background, minimalistic style",
        "image_size": "1024x1024",
        "num_images": 1
    }
    
    # Doubao-Seedance 视频生成测试参数
    VIDEO_TEST_PAYLOAD_2_0 = {
        "model": "doubao-seedance-2.0",
        "prompt": "a simple test video",
        "duration": 5
    }
    
    VIDEO_TEST_PAYLOAD_1_5 = {
        "model": "doubao-seedance-1.5",
        "prompt": "a simple test video",
        "duration": 5
    }
    
    def verify_image_api(self, api_key: str) -> Tuple[bool, str]:
        """
        验证图片生成 API
        
        Returns:
            (success, message)
        """
        endpoint = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(
                endpoint,
                headers=headers,
                json=self.IMAGE_TEST_PAYLOAD,
                timeout=30
            )
            
            if response.status_code == 200:
                return True, "✅ 图片 API 验证成功"
            elif response.status_code == 401:
                return False, "❌ API Key 无效，请检查"
            elif response.status_code == 429:
                return False, "❌ 请求频率超限，请稍后重试"
            else:
                return False, f"❌ 验证失败：{response.status_code}"
                
        except requests.exceptions.Timeout:
            return False, "❌ 请求超时，请检查网络"
        except requests.exceptions.RequestException as e:
            return False, f"❌ 网络错误：{str(e)}"
    
    def verify_video_api(self, api_endpoint: str, api_key: str, model_version: str) -> Tuple[bool, str]:
        """
        验证视频生成 API
        
        Returns:
            (success, message)
        """
        # 根据版本选择测试参数
        if model_version == "2.0":
            payload = self.VIDEO_TEST_PAYLOAD_2_0
        else:
            payload = self.VIDEO_TEST_PAYLOAD_1_5
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(
                api_endpoint,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                # 检查是否有任务 ID 返回
                if "data" in data or "task_id" in data:
                    return True, "✅ 视频 API 验证成功"
                else:
                    return True, "✅ 视频 API 验证成功（接口响应正常）"
            elif response.status_code == 401:
                return False, "❌ API Key 无效，请检查"
            elif response.status_code == 429:
                return False, "❌ 请求频率超限，请稍后重试"
            else:
                return False, f"❌ 验证失败：{response.status_code}"
                
        except requests.exceptions.Timeout:
            return False, "❌ 请求超时，请检查网络"
        except requests.exceptions.RequestException as e:
            return False, f"❌ 网络错误：{str(e)}"


# 全局验证器实例
api_verifier = APIVerifier()
