#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件 - 配音软件设置

版权所有 (C) BH2VLF
本软件为开源软件，遵循MIT许可证
"""

import json
import os

class Config:
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.default_config = {
            "voice_engine": "google",  # google 或 local
            "speech_rate": 150,        # 语速 (50-300)
            "volume": 0.8,             # 音量 (0.1-1.0)
            "language": "zh-cn",      # 语言
            "output_dir": "output",    # 输出目录
            "auto_play": False,        # 自动播放
            "save_format": "mp3"      # 保存格式
        }
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合并默认配置，确保所有设置都存在
                    for key, value in self.default_config.items():
                        if key not in config:
                            config[key] = value
                    return config
            except Exception as e:
                print(f"加载配置文件失败: {e}")
                return self.default_config.copy()
        else:
            return self.default_config.copy()
    
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def get(self, key, default=None):
        """获取配置值"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """设置配置值"""
        self.config[key] = value
        return self.save_config()
    
    def ensure_output_dir(self):
        """确保输出目录存在"""
        output_dir = self.get('output_dir', 'output')
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        return output_dir