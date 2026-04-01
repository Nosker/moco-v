#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MOCO Video Producer V12.2 - 主程序
严格遵循用户确认流程：需求→大纲→分镜→参考图→视频→合并
"""

import sys
import os
import json
import requests
import re
import time
import subprocess
from pathlib import Path
from typing import Dict, Optional, Any, List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config_manager import config_manager
from verify_api import api_verifier

VERSION = "12.2.0"

# 场景匹配规则
SCENE_MAPPING = {
    "苹果": "果园",
    "水果": "果园",
    "蛋糕": "蛋糕店",
    "面包": "面包店",
    "餐饮": "餐厅",
    "饭店": "餐厅",
    "火锅": "火锅店",
    "咖啡": "咖啡馆",
    "奶茶": "奶茶店",
    "服装": "服装店",
    "美妆": "化妆台",
    "手机": "科技展厅",
    "电脑": "办公室",
    "汽车": "停车场",
}


def get_output_dir(topic: str) -> Path:
    """获取输出目录"""
    if os.path.exists("/workspace"):
        base = Path("/workspace/output")
    elif os.name == "nt":
        base = Path.home() / "Desktop"
    else:
        base = Path("/mnt/e/桌面")
    base.mkdir(parents=True, exist_ok=True)
    return base / topic


def get_scene_for_topic(topic: str) -> str:
    """根据主题获取合适场景"""
    for keyword, scene in SCENE_MAPPING.items():
        if keyword in topic:
            return scene
    return "专业摄影棚"  # 默认场景


class MOCOVideoProducer:
    """MOCO 视频制作器 - 严格按流程执行"""
    
    def __init__(self):
        self.config = config_manager.load()
        self.image_api_key = self.config.get("image_model", {}).get("api_key", "")
        self.video_config = self.config.get("video_model", {})
        self.topic = ""
        self.duration = 5
        self.shots = 1
        self.dialect = None
        self.role_desc = ""
        self.outline = ""
        self.scene_prompts = []
        self.reference_images = []
        self.video_files = []
        
    def parse_user_request(self, user_input: str) -> Dict[str, Any]:
        """解析用户需求"""
        info = {"topic": "产品视频", "duration": 5, "shots": 1, "dialect": None, "role": None}
        
        time_match = re.search(r'(\d+)\s*秒', user_input)
        if time_match:
            info["duration"] = int(time_match.group(1))
        info["shots"] = max(1, info["duration"] // 5)
        
        if "苹果" in user_input:
            info["topic"] = "红富士苹果"
        elif "蛋糕" in user_input:
            info["topic"] = "蛋糕店"
        elif "视频" in user_input:
            match = re.search(r'(.+?)视频', user_input)
            if match:
                info["topic"] = match.group(1).strip()
        
        if "方言" in user_input:
            if "陕西" in user_input:
                info["dialect"] = "陕西方言"
            elif "四川" in user_input:
                info["dialect"] = "四川方言"
        
        if "美女" in user_input or "年轻" in user_input:
            info["role"] = "年轻美女，皮肤白"
        
        return info
    
    def confirm_requirements(self, info: Dict[str, Any]):
        """确认需求"""
        print("\n" + "="*60)
        print("📋 需求确认")
        print("="*60)
        print(f"├─ 主题：{info['topic']}")
        print(f"├─ 时长：{info['duration']}秒（{info['shots']}镜头×5 秒）")
        if info.get('dialect'):
            print(f"├─ 配音：{info['dialect']}")
        if info.get('role'):
            print(f"├─ 人物：{info['role']}")
        print(f"└─ 镜头：{info['shots']}个")
        
        confirm = input("\n确认无误？(y/n): ").strip().lower()
        return confirm == 'y'
    
    def generate_outline(self, info: Dict[str, Any]) -> str:
        """生成视频大纲 - 自动匹配场景"""
        print("\n📝 正在创作视频大纲...")
        
        # 获取合适场景
        scene = get_scene_for_topic(info['topic'])
        
        outline = f"""
【{info['topic']}】{info['duration']}秒短视频大纲

核心主题：展示{info['topic']}的特点与魅力
拍摄场景：{scene}
目标受众：潜在消费者
视频风格：商业摄影风格，专业质感

镜头规划：
"""
        scene_hints = ["主场景展示", "细节特写", "使用场景", "包装展示", "品牌展示"]
        for i in range(info['shots']):
            outline += f"  镜头{i+1}（5 秒）：{scene_hints[i % len(scene_hints)]}\n"
        
        if info.get('dialect'):
            outline += f"\n配音语言：{info['dialect']}\n"
        if info.get('role'):
            outline += f"出镜人物：{info['role']}\n"
        
        return outline
    
    def confirm_outline(self, outline: str) -> bool:
        """确认大纲"""
        print("\n" + "="*60)
        print("📋 视频大纲")
        print("="*60)
        print(outline)
        print("="*60)
        print("y - 确认，继续分镜头脚本")
        print("n - 修改大纲")
        choice = input("请选择 [y/n]: ").strip().lower()
        return choice == 'y'
    
    def generate_scene_prompts(self, info: Dict[str, Any], outline: str) -> List[str]:
        """生成分镜头脚本（SD1.5 格式）"""
        print("\n🎬 正在创作分镜头脚本...")
        
        # 获取场景
        scene = get_scene_for_topic(info['topic'])
        
        prompts = []
        if info.get('role'):
            role = "模特小雅，consistent appearance, realistic skin texture, natural face, 白色衬衫，浅蓝色牛仔裤"
        else:
            role = ""
        
        # 根据场景生成连贯的提示词
        scene_prompts = [
            ("cinematic wide shot", f"{scene}全景，{info['topic']}在画面中央，明亮光线，专业商业摄影"),
            ("macro close-up shot", f"{info['topic']}细节特写，柔和光线，质感清晰"),
            ("medium shot", f"{scene}中景，{info['topic']}使用场景，自然光线"),
        ]
        
        for i in range(info['shots']):
            shot_type, scene_desc = scene_prompts[i % len(scene_prompts)]
            prompt = f"photorealistic, commercial product photography, {shot_type}, {scene_desc}"
            if role:
                prompt += f", {role}"
            prompt += ", sharp focus, 8k, high detail, natural color grading, natural lighting"
            prompts.append(prompt)
        
        self.scene_prompts = prompts
        return prompts
    
    def confirm_scene_prompts(self, prompts: List[str]) -> bool:
        """确认分镜头脚本"""
        print("\n" + "="*60)
        print("🎬 分镜头脚本（SD1.5 格式）")
        print("="*60)
        for i, p in enumerate(prompts):
            print(f"\n镜头{i+1}：{p[:100]}...")
        print("\n" + "="*60)
        print("y - 确认，继续参考图")
        print("n - 修改脚本")
        choice = input("请选择 [y/n]: ").strip().lower()
        return choice == 'y'
    
    def choose_reference_source(self) -> str:
        """选择参考图来源"""
        print("\n" + "="*60)
        print("📸 选择参考图来源")
        print("="*60)
        print("1️⃣  AI 生成图片")
        print("2️⃣  上传图片（png 格式）")
        choice = input("请选择 [1-2]: ").strip()
        return "generate" if choice == "1" else "upload"
    
    def upload_images(self, max_images: int) -> List[str]:
        """用户上传参考图"""
        print("\n📸 请上传图片（png 格式，最多{}张）".format(max_images))
        print("提示：将图片文件拖拽到对话框，或发送图片文件路径")
        
        images = []
        while True:
            more = input("是否还有要上传的图片？(y/n): ").strip().lower()
            if more == 'n':
                break
            print("  请发送图片...")
        
        return images
    
    def generate_reference_images(self, prompts: List[str]) -> List[str]:
        """生成参考图"""
        print("\n🎨 正在生成参考图...")
        image_urls = []
        endpoint = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
        
        for i, prompt in enumerate(prompts):
            print(f"  生成镜头{i+1}参考图...")
            payload = {"model": "doubao-seedream-5-0-260128", "prompt": prompt, "size": "2048x1920"}
            headers = {"Authorization": f"Bearer {self.image_api_key}", "Content-Type": "application/json"}
            
            try:
                response = requests.post(endpoint, headers=headers, json=payload, timeout=60)
                if response.status_code == 200:
                    data = response.json()
                    url = data.get("data", [{}])[0].get("url")
                    if url:
                        image_urls.append(url)
                        print(f"  ✅ 镜头{i+1}参考图生成成功")
                        print(f"  链接：{url}")
            except Exception as e:
                print(f"  ❌ 生成失败：{e}")
        
        return image_urls
    
    def generate_video(self, image_url: str, shot_index: int, total_shots: int) -> Optional[str]:
        """生成单个镜头视频"""
        print(f"\n🎬 正在生成镜头{shot_index}/{total_shots}...")
        
        api_key = self.video_config.get("api_key")
        endpoint = self.video_config.get("api_endpoint")
        model = self.video_config.get("name", "Doubao-Seedance-1.5")
        model_id = "doubao-seedance-1-5-pro-251215" if "1.5" in model else "doubao-seedance-2-0"
        
        # 水印设置为 false
        payload = {
            "model": model_id,
            "content": [
                {"type": "text", "text": f"{self.topic}宣传视频 --duration 5 --watermark false"},
                {"type": "image_url", "image_url": {"url": image_url}}
            ]
        }
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        
        try:
            response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                task_id = response.json().get("id") or response.json().get("data", {}).get("id")
                print(f"  任务 ID: {task_id}")
                
                # 轮询 20 分钟，每 30 秒汇报
                for attempt in range(40):
                    time.sleep(30)
                    status_url = f"{endpoint.rsplit('/', 1)[0]}/tasks/{task_id}"
                    status_response = requests.get(status_url, headers=headers, timeout=30)
                    if status_response.status_code == 200:
                        status = status_response.json().get("status", "")
                        print(f"  生成中... {(attempt+1)*30}秒")
                        if status == "succeeded":
                            video_data = status_response.json().get("data", {}).get("output", {})
                            video_url = video_data.get("video_url")
                            if video_url:
                                print(f"  ✅ 镜头{shot_index}生成成功")
                                print(f"  链接：{video_url}")
                                return video_url
                        elif status == "failed":
                            print(f"  ❌ 镜头{shot_index}生成失败")
                            return None
        except Exception as e:
            print(f"  ❌ 生成失败：{e}")
        return None
    
    def download_video(self, url: str, output_path: Path) -> bool:
        """下载视频"""
        try:
            response = requests.get(url, timeout=120)
            if response.status_code == 200:
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                return True
        except Exception as e:
            print(f"  下载失败：{e}")
        return False
    
    def merge_videos(self, video_files: List[Path], output_path: Path) -> bool:
        """合并视频"""
        print("\n🎬 正在合并视频...")
        list_file = output_path.parent / "videos.txt"
        with open(list_file, 'w') as f:
            for v in video_files:
                f.write(f"file '{v}'\n")
        try:
            subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', str(list_file), '-c', 'copy', str(output_path)], check=True, capture_output=True)
            list_file.unlink()
            print(f"  ✅ 合并完成：{output_path}")
            return True
        except Exception as e:
            print(f"  ❌ 合并失败：{e}")
            return False
    
    def run(self, user_input: str):
        """主流程"""
        print("\n" + "="*60)
        print("🎬 MOCO Video Producer V12.2")
        print("="*60)
        
        # Step 1: 解析需求
        info = self.parse_user_request(user_input)
        self.topic = info["topic"]
        self.duration = info["duration"]
        self.shots = info["shots"]
        self.dialect = info.get("dialect")
        
        # Step 2: 确认需求
        if not self.confirm_requirements(info):
            print("\n❌ 已取消")
            return
        
        # Step 3: 生成大纲
        self.outline = self.generate_outline(info)
        while not self.confirm_outline(self.outline):
            new_outline = input("请输入修改后的大纲：").strip()
            if new_outline:
                self.outline = new_outline
        
        # Step 4: 生成提示词
        prompts = self.generate_scene_prompts(info, self.outline)
        while not self.confirm_scene_prompts(prompts):
            print("请输入要修改的镜头号和新的提示词")
        
        # Step 5: 选择参考图来源
        source = self.choose_reference_source()
        if source == "upload":
            self.reference_images = self.upload_images(self.shots)
        else:
            self.reference_images = self.generate_reference_images(prompts)
        
        # Step 6: 逐个生成视频
        output_dir = get_output_dir(self.topic)
        for i, img_url in enumerate(self.reference_images):
            video_url = self.generate_video(img_url, i+1, len(self.reference_images))
            if video_url:
                video_path = output_dir / f"{self.topic}_镜头{i+1}.mp4"
                if self.download_video(video_url, video_path):
                    self.video_files.append(video_path)
                    print(f"  ✅ 镜头{i+1}已保存")
        
        # Step 7: 合并
        if len(self.video_files) > 1:
            merged = output_dir / f"{self.topic}_完整版.mp4"
            self.merge_videos(self.video_files, merged)
        
        # Step 8: 完成
        print("\n" + "="*60)
        print("✅ 视频制作完成！")
        print("="*60)
        print(f"📁 输出目录：{output_dir}")
        print(f"📹 镜头数量：{len(self.video_files)}个")
        if len(self.video_files) > 1:
            print(f"🎬 完整视频：{self.topic}_完整版.mp4")
        print(f"⏱️ 总时长：{len(self.video_files) * 5}秒")


def main():
    """入口函数"""
    if not config_manager.is_configured():
        print("\n⚠️  首次使用，需要配置 API Key")
        
        # Step 1: 图片 API
        print("\n🎨 第一步：配置图片生成模型")
        print("模型：Doubao-Seedream-5.0-lite")
        api_key = input("请输入 API Key: ").strip()
        print("\n正在验证...")
        success, msg = api_verifier.verify_image_api(api_key)
        print(msg)
        if not success:
            return
        
        # Step 2: 视频 API
        print("\n🎬 第二步：配置视频生成模型")
        print("1 - Doubao-Seedance-2.0（3 张图/镜头，推荐）")
        print("2 - Doubao-Seedance-1.5（1 张图/镜头）")
        choice = input("请选择 [1-2]: ").strip()
        endpoint = input("请输入 API 端点：").strip()
        api_key = input("请输入 API Key: ").strip()
        print("\n正在验证...")
        version = "2.0" if choice == "1" else "1.5"
        success, msg = api_verifier.verify_video_api(endpoint, api_key, version)
        print(msg)
        if not success:
            return
        
        # 保存
        config_manager.save({
            "image_model": {"name": "doubao-seedream-5-0-260128", "api_key": api_key, "verified": True},
            "video_model": {"name": f"Doubao-Seedance-{version}", "api_endpoint": endpoint, "api_key": api_key, "verified": True}
        })
        print("\n✅ 配置完成！")
    
    print("\n💡 发送视频制作请求，例如：'帮我做个苹果促销视频，15 秒，陕西方言'")


if __name__ == "__main__":
    main()
