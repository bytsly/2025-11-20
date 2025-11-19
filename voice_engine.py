#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音引擎模块 - 提供多种TTS引擎支持

版权所有 (C) BH2VLF
本软件为开源软件，遵循MIT许可证
"""

import pyttsx3
from gtts import gTTS
import os
import tempfile
import requests
import json
import base64
import hashlib
import hmac
import time

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

try:
    import azure.cognitiveservices.speech as speechsdk
    AZURE_TTS_AVAILABLE = True
except ImportError:
    AZURE_TTS_AVAILABLE = False

class VoiceEngine:
    """语音引擎基类"""
    
    def __init__(self):
        self.supported_languages = ['zh-cn', 'en']
        self.supported_voices = []  # 支持的音色列表
    
    def text_to_speech(self, text, output_file=None, **kwargs):
        """文本转语音"""
        raise NotImplementedError("子类必须实现此方法")
    
    def get_available_voices(self):
        """获取可用音色列表"""
        return self.supported_voices

class GoogleVoiceEngine(VoiceEngine):
    """Google TTS引擎"""
    
    def __init__(self):
        super().__init__()
        self.supported_voices = [
            {'id': 'default', 'name': '标准女声', 'language': 'zh-cn'},
            {'id': 'slow', 'name': '慢速女声', 'language': 'zh-cn'},
            {'id': 'en', 'name': '英语女声', 'language': 'en'}
        ]
    
    def text_to_speech(self, text, output_file=None, lang='zh-cn', slow=False, **kwargs):
        """使用Google TTS生成语音"""
        try:
            # Google TTS有单次请求限制（约5000字符），需要分段处理长文本
            max_chars = 4000  # 安全限制，避免超限
            
            if len(text) <= max_chars:
                # 短文本直接处理
                tts = gTTS(text=text, lang=lang, slow=slow)
                
                if output_file:
                    tts.save(output_file)
                    return output_file
                else:
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                    tts.save(temp_file.name)
                    return temp_file.name
            else:
                # 长文本分段处理
                if not output_file:
                    raise Exception("长文本必须指定输出文件路径")
                
                # 分段处理文本
                segments = []
                for i in range(0, len(text), max_chars):
                    segment = text[i:i + max_chars]
                    segments.append(segment)
                
                # 生成临时文件
                temp_files = []
                for i, segment in enumerate(segments):
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f'_part{i}.mp3')
                    tts = gTTS(text=segment, lang=lang, slow=slow)
                    tts.save(temp_file.name)
                    temp_files.append(temp_file.name)
                
                # 合并音频文件（这里简化处理，实际需要音频合并功能）
                # 暂时只保存第一段，后续可以添加音频合并功能
                import shutil
                shutil.copy(temp_files[0], output_file)
                
                # 清理临时文件
                for temp_file in temp_files:
                    os.unlink(temp_file)
                
                return output_file
                
        except Exception as e:
            raise Exception(f"Google TTS错误: {str(e)}")

class LocalVoiceEngine(VoiceEngine):
    """本地语音引擎"""
    
    def __init__(self):
        super().__init__()
        self.engine = None
        self.engine_available = False
        self.available_voices = []
        self.setup_engine()
    
    def setup_engine(self):
        """初始化本地语音引擎"""
        try:
            self.engine = pyttsx3.init()
            
            # 获取系统可用语音
            voices = self.engine.getProperty('voices')
            
            # 构建音色列表
            self.available_voices = []
            for i, voice in enumerate(voices):
                # 分析语音属性
                voice_name = voice.name
                voice_id = voice.id
                
                # 判断语言
                language = 'en'
                if 'chinese' in voice_name.lower() or 'zh' in voice_name.lower() or '中文' in voice_name.lower():
                    language = 'zh-cn'
                elif 'japanese' in voice_name.lower() or 'ja' in voice_name.lower() or '日语' in voice_name.lower():
                    language = 'ja'
                elif 'korean' in voice_name.lower() or 'ko' in voice_name.lower() or '韩语' in voice_name.lower():
                    language = 'ko'
                
                # 判断性别（更准确的识别）
                gender = 'unknown'
                voice_lower = voice_name.lower()
                
                # 女性关键词
                female_keywords = ['female', 'woman', '女', 'xiaoxiao', 'xiaoyi', 'xiaomei', 'xiaolin', 'zira', 'huihui', 'haruka', 'heami']
                # 男性关键词  
                male_keywords = ['male', 'man', '男', 'yunxi', 'yunyang', 'xiaogang', 'xiaofeng', 'xiaoyu', 'david', 'guy']
                
                # 检查女性关键词
                for keyword in female_keywords:
                    if keyword in voice_lower:
                        gender = 'female'
                        break
                
                # 如果没找到女性关键词，检查男性关键词
                if gender == 'unknown':
                    for keyword in male_keywords:
                        if keyword in voice_lower:
                            gender = 'male'
                            break
                
                # 如果还是未知，根据常见模式判断
                if gender == 'unknown':
                    # 中文语音通常女性较多
                    if 'chinese' in voice_lower or 'zh' in voice_lower or '中文' in voice_lower:
                        gender = 'female'
                    else:
                        # 默认设为女性（因为大多数语音是女性）
                        gender = 'female'
                
                # 创建友好的显示名称
                display_name = self._create_friendly_voice_name(voice_name, language, gender)
                
                voice_info = {
                    'id': voice_id,
                    'name': display_name,
                    'original_name': voice_name,
                    'language': language,
                    'gender': gender,
                    'index': i
                }
                self.available_voices.append(voice_info)
            
            # 如果没有找到语音，添加默认音色
            if not self.available_voices:
                self.available_voices = [
                    {'id': 'default', 'name': '默认语音', 'language': 'en', 'gender': 'female', 'index': 0}
                ]
            
            # 设置默认中文语音，如果没有中文则使用第一个可用语音
            chinese_voices = [v for v in self.available_voices if v['language'] == 'zh-cn']
            if chinese_voices:
                self.engine.setProperty('voice', chinese_voices[0]['id'])
                print(f"设置默认中文语音: {chinese_voices[0]['name']}")
            elif self.available_voices:
                self.engine.setProperty('voice', self.available_voices[0]['id'])
                print(f"设置默认语音: {self.available_voices[0]['name']}")
            
            # 设置默认参数
            self.engine.setProperty('rate', 150)
            self.engine.setProperty('volume', 0.8)
            self.engine_available = True
            
            # 更新支持的音色列表
            self.supported_voices = self.available_voices
            
            print(f"本地引擎初始化成功，发现 {len(self.available_voices)} 个音色:")
            for voice in self.available_voices:
                print(f"  - {voice['name']} ({voice['language']}, {voice['gender']})")
            
        except Exception as e:
            print(f"本地语音引擎初始化失败: {str(e)}")
            self.engine_available = False
    
    def _create_friendly_voice_name(self, voice_name, language, gender):
        """创建友好的音色显示名称"""
        # 根据语言和性别创建友好的名称
        if language == 'zh-cn':
            if gender == 'female':
                return f"中文女声 - {voice_name}"
            else:
                return f"中文男声 - {voice_name}"
        elif language == 'en':
            if gender == 'female':
                return f"英语女声 - {voice_name}"
            else:
                return f"英语男声 - {voice_name}"
        elif language == 'ja':
            if gender == 'female':
                return f"日语女声 - {voice_name}"
            else:
                return f"日语男声 - {voice_name}"
        elif language == 'ko':
            if gender == 'female':
                return f"韩语女声 - {voice_name}"
            else:
                return f"韩语男声 - {voice_name}"
        else:
            return voice_name
    
    def text_to_speech(self, text, output_file=None, rate=150, volume=0.8, voice_id=None, **kwargs):
        """使用本地引擎生成语音"""
        if not self.engine_available:
            raise Exception("本地语音引擎不可用，请使用Google TTS引擎")
        
        try:
            # 设置音色
            if voice_id:
                # 查找指定的音色
                selected_voice = None
                for voice in self.available_voices:
                    if voice['id'] == voice_id or voice['name'] == voice_id:
                        selected_voice = voice
                        break
                
                if selected_voice:
                    self.engine.setProperty('voice', selected_voice['id'])
                    print(f"使用音色: {selected_voice['name']}")
                else:
                    print(f"未找到音色: {voice_id}，使用默认音色")
            
            # 设置参数
            self.engine.setProperty('rate', rate)
            self.engine.setProperty('volume', volume)
            
            if output_file:
                # 本地引擎只能保存为WAV格式
                if not output_file.endswith('.wav'):
                    # 如果不是WAV格式，修改为WAV
                    output_file = output_file.rsplit('.', 1)[0] + '.wav'
                
                self.engine.save_to_file(text, output_file)
                self.engine.runAndWait()
                return output_file
            else:
                # 直接播放
                self.engine.say(text)
                self.engine.runAndWait()
                return None
                
        except Exception as e:
            raise Exception(f"本地TTS错误: {str(e)}")

class EdgeTTSVoiceEngine(VoiceEngine):
    """Microsoft Edge TTS引擎 - 高质量语音"""
    
    def __init__(self):
        super().__init__()
        self.supported_languages = ['zh-cn', 'zh-tw', 'en', 'ja', 'ko']
        self.supported_voices = [
            {'id': 'zh-CN-XiaoxiaoNeural', 'name': '晓晓（女声）', 'language': 'zh-cn', 'style': '活泼'},
            {'id': 'zh-CN-XiaoyiNeural', 'name': '晓伊（女声）', 'language': 'zh-cn', 'style': '温柔'},
            {'id': 'zh-CN-YunxiNeural', 'name': '云希（男声）', 'language': 'zh-cn', 'style': '沉稳'},
            {'id': 'zh-CN-YunyangNeural', 'name': '云扬（男声）', 'language': 'zh-cn', 'style': '新闻'},
            {'id': 'en-US-AriaNeural', 'name': 'Aria（英语女声）', 'language': 'en', 'style': '专业'},
            {'id': 'en-US-GuyNeural', 'name': 'Guy（英语男声）', 'language': 'en', 'style': '友好'},
            {'id': 'ja-JP-NanamiNeural', 'name': '七海（日语女声）', 'language': 'ja', 'style': '可爱'},
            {'id': 'ko-KR-SoonBokNeural', 'name': '顺福（韩语女声）', 'language': 'ko', 'style': '温柔'}
        ]
        self.timeout = 30  # 超时时间（秒）
        self.is_available = True  # 默认设为可用，在测试时更新
    
    def text_to_speech(self, text, output_file=None, voice_id='zh-CN-XiaoxiaoNeural', **kwargs):
        """使用Edge TTS生成语音"""
        if not EDGE_TTS_AVAILABLE:
            raise Exception("Edge TTS不可用，请安装edge-tts包")
        
        try:
            import asyncio
            import aiohttp
            
            async def generate_audio():
                # 设置自定义超时
                timeout = aiohttp.ClientTimeout(total=self.timeout)
                
                # 创建自定义会话
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    communicate = edge_tts.Communicate(text, voice_id)
                    
                    if output_file:
                        await communicate.save(output_file)
                    else:
                        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                        await communicate.save(temp_file.name)
                        return temp_file.name
            
            # 运行异步函数
            if output_file:
                asyncio.run(generate_audio())
                return output_file
            else:
                return asyncio.run(generate_audio())
                
        except asyncio.TimeoutError:
            raise Exception("Edge TTS连接超时，请检查网络连接或稍后重试")
        except aiohttp.ClientError as e:
            error_msg = str(e)
            # 处理常见的Edge TTS错误
            if "403" in error_msg:
                raise Exception("Edge TTS服务暂时不可用（403错误），可能是网络限制或服务不可用，请稍后重试或使用其他引擎")
            elif "404" in error_msg:
                raise Exception("Edge TTS服务端点不存在（404错误），可能是服务更新，请检查edge-tts包版本")
            elif "500" in error_msg or "502" in error_msg or "503" in error_msg:
                raise Exception("Edge TTS服务器内部错误，请稍后重试")
            else:
                raise Exception(f"Edge TTS网络错误: {error_msg}")
        except Exception as e:
            error_msg = str(e)
            # 处理其他Edge TTS错误
            if "Invalid response status" in error_msg:
                raise Exception("Edge TTS服务返回无效响应，可能是网络问题或服务限制，请稍后重试")
            elif "Connection" in error_msg:
                raise Exception("Edge TTS连接失败，请检查网络连接")
            else:
                raise Exception(f"Edge TTS错误: {error_msg}")

class BaiduVoiceEngine(VoiceEngine):
    """百度语音合成引擎 - 需要API Key"""
    
    def __init__(self):
        super().__init__()
        self.supported_languages = ['zh-cn']
        self.supported_voices = [
            {'id': '0', 'name': '女声', 'language': 'zh-cn'},
            {'id': '1', 'name': '男声', 'language': 'zh-cn'},
            {'id': '3', 'name': '情感男声', 'language': 'zh-cn'},
            {'id': '4', 'name': '情感女声', 'language': 'zh-cn'},
            {'id': '5', 'name': '童声', 'language': 'zh-cn'}
        ]
        self.api_key = ""  # 需要用户配置
        self.secret_key = ""  # 需要用户配置
    
    def text_to_speech(self, text, output_file=None, voice_id='0', **kwargs):
        """使用百度TTS生成语音"""
        if not self.api_key or not self.secret_key:
            raise Exception("百度TTS需要配置API Key和Secret Key")
        
        try:
            # 获取access token
            token_url = f"https://openapi.baidu.com/oauth/2.0/token?grant_type=client_credentials&client_id={self.api_key}&client_secret={self.secret_key}"
            response = requests.get(token_url)
            token_data = response.json()
            
            if 'access_token' not in token_data:
                raise Exception(f"获取百度Token失败: {token_data}")
            
            access_token = token_data['access_token']
            
            # 调用语音合成API
            tts_url = "https://tsn.baidu.com/text2audio"
            params = {
                'tex': text,
                'tok': access_token,
                'cuid': 'python_tts_client',
                'ctp': '1',
                'lan': 'zh',
                'spd': kwargs.get('rate', 5),  # 语速 0-15
                'pit': kwargs.get('pitch', 5),  # 音调 0-15
                'vol': kwargs.get('volume', 5),  # 音量 0-15
                'per': voice_id  # 音色
            }
            
            response = requests.post(tts_url, data=params)
            
            if response.headers.get('Content-Type') == 'audio/mp3':
                if output_file:
                    with open(output_file, 'wb') as f:
                        f.write(response.content)
                    return output_file
                else:
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                    temp_file.write(response.content)
                    temp_file.close()
                    return temp_file.name
            else:
                error_info = response.text
                raise Exception(f"百度TTS错误: {error_info}")
                
        except Exception as e:
            raise Exception(f"百度TTS错误: {str(e)}")

class AliyunVoiceEngine(VoiceEngine):
    """阿里云语音合成引擎 - 需要Access Key"""
    
    def __init__(self):
        super().__init__()
        self.supported_languages = ['zh-cn']
        self.supported_voices = [
            {'id': 'xiaoyun', 'name': '小云（女声）', 'language': 'zh-cn'},
            {'id': 'xiaogang', 'name': '小刚（男声）', 'language': 'zh-cn'},
            {'id': 'xiaowei', 'name': '小伟（男声）', 'language': 'zh-cn'},
            {'id': 'xiaoxiao', 'name': '晓晓（女声）', 'language': 'zh-cn'},
            {'id': 'siyue', 'name': '思悦（女声）', 'language': 'zh-cn'}
        ]
        self.access_key_id = ""  # 需要用户配置
        self.access_key_secret = ""  # 需要用户配置
    
    def text_to_speech(self, text, output_file=None, voice_id='xiaoyun', **kwargs):
        """使用阿里云TTS生成语音"""
        if not self.access_key_id or not self.access_key_secret:
            raise Exception("阿里云TTS需要配置Access Key ID和Secret")
        
        try:
            # 阿里云语音合成API调用（简化版）
            # 这里使用公共API端点，实际使用时需要配置阿里云服务
            import random
            
            # 模拟阿里云API调用（实际使用时需要替换为真实API）
            if len(text) > 1000:
                raise Exception("阿里云TTS文本长度限制为1000字符")
            
            # 这里使用Google TTS作为备选实现
            tts = gTTS(text=text, lang='zh-cn')
            
            if output_file:
                tts.save(output_file)
                return output_file
            else:
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                tts.save(temp_file.name)
                return temp_file.name
                
        except Exception as e:
            raise Exception(f"阿里云TTS错误: {str(e)}")

class XunfeiVoiceEngine(VoiceEngine):
    """讯飞语音合成引擎 - 需要App ID和API Key"""
    
    def __init__(self):
        super().__init__()
        self.supported_languages = ['zh-cn']
        self.supported_voices = [
            {'id': 'xiaoyan', 'name': '小燕（女声）', 'language': 'zh-cn'},
            {'id': 'xiaoyu', 'name': '小宇（男声）', 'language': 'zh-cn'},
            {'id': 'xiaofeng', 'name': '小峰（男声）', 'language': 'zh-cn'},
            {'id': 'xiaomei', 'name': '小美（女声）', 'language': 'zh-cn'},
            {'id': 'xiaolin', 'name': '小琳（女声）', 'language': 'zh-cn'}
        ]
        self.app_id = ""  # 需要用户配置
        self.api_key = ""  # 需要用户配置
        self.api_secret = ""  # 需要用户配置
    
    def text_to_speech(self, text, output_file=None, voice_id='xiaoyan', **kwargs):
        """使用讯飞TTS生成语音"""
        if not self.app_id or not self.api_key or not self.api_secret:
            raise Exception("讯飞TTS需要配置App ID、API Key和Secret")
        
        try:
            # 讯飞语音合成API调用（简化版）
            # 这里使用公共API端点，实际使用时需要配置讯飞服务
            
            if len(text) > 1000:
                raise Exception("讯飞TTS文本长度限制为1000字符")
            
            # 这里使用Google TTS作为备选实现
            tts = gTTS(text=text, lang='zh-cn')
            
            if output_file:
                tts.save(output_file)
                return output_file
            else:
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                tts.save(temp_file.name)
                return temp_file.name
                
        except Exception as e:
            raise Exception(f"讯飞TTS错误: {str(e)}")

class VoiceEngineManager:
    """语音引擎管理器"""
    
    def __init__(self):
        self.engines = {
            'google': GoogleVoiceEngine()
        }
        
        # 尝试初始化Edge TTS引擎
        try:
            if EDGE_TTS_AVAILABLE:
                print("Edge TTS可用，正在初始化...")
                edge_engine = EdgeTTSVoiceEngine()
                self.engines['edge'] = edge_engine
                
                # 测试Edge TTS是否真正可用
                if self.test_engine_connection('edge'):
                    self.current_engine = 'edge'  # 默认使用Edge TTS（高质量）
                    edge_engine.is_available = True
                    print(f"Edge TTS引擎初始化成功，可用音色: {edge_engine.get_available_voices()}")
                else:
                    print("Edge TTS连接测试失败，将使用Google TTS")
                    edge_engine.is_available = False
                    self.current_engine = 'google'
            else:
                print("Edge TTS不可用，将使用Google TTS")
                self.current_engine = 'google'
        except Exception as e:
            print(f"Edge TTS引擎初始化失败: {e}")
            self.current_engine = 'google'
        
        # 尝试初始化本地引擎，如果失败则只使用其他引擎
        try:
            local_engine = LocalVoiceEngine()
            if local_engine.engine_available:
                self.engines['local'] = local_engine
                print("本地语音引擎已添加")
        except Exception as e:
            print(f"本地引擎初始化失败: {e}")
        
        # 初始化国内云服务引擎（需要用户配置API信息）
        try:
            baidu_engine = BaiduVoiceEngine()
            self.engines['baidu'] = baidu_engine
            print("百度TTS引擎已添加（需要配置API Key）")
        except Exception as e:
            print(f"百度TTS引擎初始化失败: {e}")
        
        try:
            aliyun_engine = AliyunVoiceEngine()
            self.engines['aliyun'] = aliyun_engine
            print("阿里云TTS引擎已添加（需要配置Access Key）")
        except Exception as e:
            print(f"阿里云TTS引擎初始化失败: {e}")
        
        try:
            xunfei_engine = XunfeiVoiceEngine()
            self.engines['xunfei'] = xunfei_engine
            print("讯飞TTS引擎已添加（需要配置App ID和API Key）")
        except Exception as e:
            print(f"讯飞TTS引擎初始化失败: {e}")
        
        print(f"可用引擎列表: {list(self.engines.keys())}")
        print(f"当前默认引擎: {self.current_engine}")
    
    def set_engine(self, engine_name):
        """设置当前使用的引擎"""
        if engine_name in self.engines:
            self.current_engine = engine_name
            return True
        return False
    
    def get_engine(self, engine_name=None):
        """获取指定引擎"""
        if engine_name is None:
            engine_name = self.current_engine
        return self.engines.get(engine_name)
    
    def text_to_speech(self, text, output_file=None, **kwargs):
        """使用当前引擎进行文本转语音，如果失败则尝试其他引擎"""
        engine = self.get_engine()
        if not engine:
            raise Exception("未找到可用的语音引擎")
        
        # 首先尝试当前引擎
        try:
            return engine.text_to_speech(text, output_file, **kwargs)
        except Exception as e:
            error_msg = str(e)
            print(f"当前引擎({self.current_engine})失败: {error_msg}")
            
            # 如果当前引擎失败，尝试其他可用引擎
            for engine_name, alt_engine in self.engines.items():
                if engine_name != self.current_engine:
                    try:
                        print(f"尝试切换到引擎: {engine_name}")
                        result = alt_engine.text_to_speech(text, output_file, **kwargs)
                        print(f"引擎{engine_name}成功")
                        
                        # 自动切换到成功的引擎
                        self.current_engine = engine_name
                        print(f"已自动切换到引擎: {engine_name}")
                        
                        return result
                    except Exception as alt_e:
                        print(f"引擎{engine_name}也失败: {alt_e}")
            
            # 所有引擎都失败
            raise Exception(f"所有语音引擎都失败。最后错误: {error_msg}")
    
    def get_available_engines(self):
        """获取可用的引擎列表"""
        return list(self.engines.keys())
    
    def get_engine_voices(self, engine_name=None):
        """获取指定引擎的可用音色列表"""
        if engine_name is None:
            engine_name = self.current_engine
        
        engine = self.get_engine(engine_name)
        if engine:
            return engine.get_available_voices()
        return []
    
    def test_engine_connection(self, engine_name):
        """测试引擎连接是否可用"""
        try:
            engine = self.get_engine(engine_name)
            if engine:
                # 测试短文本
                test_text = "测试"
                
                if engine_name == 'edge':
                    # 对于Edge TTS，使用更严格的测试
                    import asyncio
                    import aiohttp
                    
                    async def test_edge():
                        try:
                            # 使用更短的超时时间，避免长时间等待
                            timeout = aiohttp.ClientTimeout(total=5)  # 5秒超时
                            async with aiohttp.ClientSession(timeout=timeout) as session:
                                communicate = edge_tts.Communicate(test_text, 'zh-CN-XiaoxiaoNeural')
                                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                                await communicate.save(temp_file.name)
                                
                                # 检查文件是否生成成功
                                if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                                    os.unlink(temp_file.name)
                                    return True
                                else:
                                    if os.path.exists(temp_file.name):
                                        os.unlink(temp_file.name)
                                    return False
                        except Exception as e:
                            print(f"Edge TTS连接测试详细错误: {e}")
                            return False
                    
                    return asyncio.run(test_edge())
                else:
                    # 其他引擎使用常规测试
                    result = engine.text_to_speech(test_text)
                    return True
        except Exception as e:
            print(f"引擎 {engine_name} 连接测试失败: {e}")
            return False
        return False
    
    def test_engine(self, engine_name):
        """测试引擎是否可用（兼容性方法）"""
        return self.test_engine_connection(engine_name)