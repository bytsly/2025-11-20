
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音软件 - 文本转MP3工具
支持中文文本转语音并保存为MP3文件

版权所有 (C) BH2VLF
本软件为开源软件，遵循MIT许可证
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import threading
from voice_engine import VoiceEngineManager

class VoiceGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("配音软件 - 文本转MP3")
        self.root.geometry("800x700")  # 增加高度以容纳API配置区域
        self.root.configure(bg='#f0f0f0')
        
        # 初始化语音引擎
        self.engine = None
        self.setup_engine()
        
        # API配置存储
        self.api_configs = {
            'baidu': {'api_key': '', 'secret_key': ''},
            'aliyun': {'access_key_id': '', 'access_key_secret': ''},
            'xunfei': {'app_id': '', 'api_key': '', 'api_secret': ''}
        }
        
        self.setup_ui()
    
    def setup_engine(self):
        """初始化语音引擎管理器"""
        self.engine_manager = VoiceEngineManager()
        
        # 显示引擎状态
        available_engines = self.engine_manager.get_available_engines()
        print(f"可用引擎: {available_engines}")
        print(f"当前引擎: {self.engine_manager.current_engine}")
        
        # 测试Edge TTS连接状态
        if 'edge' in available_engines:
            edge_status = "可用" if self.engine_manager.test_engine_connection('edge') else "不可用"
            print(f"Edge TTS状态: {edge_status}")
    
    def setup_tab_control(self):
        """设置顶部标签栏"""
        # 创建Notebook（标签页容器）
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='x', padx=10, pady=5)
        
        # 主功能标签页
        self.main_tab = tk.Frame(self.notebook, bg='#f0f0f0')
        self.notebook.add(self.main_tab, text="主功能")
        
        # API配置标签页
        self.api_tab = tk.Frame(self.notebook, bg='#f0f0f0')
        self.notebook.add(self.api_tab, text="API配置")
        
        # 设置API配置界面
        self.setup_api_config_tab()
    
    def setup_api_config_tab(self):
        """设置API配置标签页"""
        # 百度API配置
        baidu_frame = tk.LabelFrame(self.api_tab, text="百度语音API配置", font=("微软雅黑", 10), 
                                   bg='#f0f0f0', fg='#2c3e50', padx=10, pady=10)
        baidu_frame.pack(fill='x', padx=20, pady=10)
        
        # 获取链接
        baidu_link_label = tk.Label(baidu_frame, text="获取API Key: https://console.bce.baidu.com/ai/" + 
                                   "#/ai/speech/overview/index", font=("微软雅黑", 8), 
                                   bg='#f0f0f0', fg='#3498db', cursor="hand2")
        baidu_link_label.grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 10))
        baidu_link_label.bind("<Button-1>", lambda e: self.open_url("https://console.bce.baidu.com/ai/#/ai/speech/overview/index"))
        
        tk.Label(baidu_frame, text="API Key:", font=("微软雅黑", 9), bg='#f0f0f0').grid(row=1, column=0, sticky='w', pady=5)
        self.baidu_api_key = tk.Entry(baidu_frame, width=40, font=("微软雅黑", 9))
        self.baidu_api_key.grid(row=1, column=1, padx=5, pady=5)
        self.baidu_api_key.insert(0, self.api_configs['baidu']['api_key'])
        
        tk.Label(baidu_frame, text="Secret Key:", font=("微软雅黑", 9), bg='#f0f0f0').grid(row=2, column=0, sticky='w', pady=5)
        self.baidu_secret_key = tk.Entry(baidu_frame, width=40, font=("微软雅黑", 9), show="*")
        self.baidu_secret_key.grid(row=2, column=1, padx=5, pady=5)
        self.baidu_secret_key.insert(0, self.api_configs['baidu']['secret_key'])
        
        # 阿里云API配置
        aliyun_frame = tk.LabelFrame(self.api_tab, text="阿里云语音API配置", font=("微软雅黑", 10), 
                                    bg='#f0f0f0', fg='#2c3e50', padx=10, pady=10)
        aliyun_frame.pack(fill='x', padx=20, pady=10)
        
        # 获取链接
        aliyun_link_label = tk.Label(aliyun_frame, text="获取Access Key: https://www.aliyun.com/product/nls", 
                                    font=("微软雅黑", 8), bg='#f0f0f0', fg='#3498db', cursor="hand2")
        aliyun_link_label.grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 10))
        aliyun_link_label.bind("<Button-1>", lambda e: self.open_url("https://www.aliyun.com/product/nls"))
        
        tk.Label(aliyun_frame, text="Access Key ID:", font=("微软雅黑", 9), bg='#f0f0f0').grid(row=1, column=0, sticky='w', pady=5)
        self.aliyun_access_key_id = tk.Entry(aliyun_frame, width=40, font=("微软雅黑", 9))
        self.aliyun_access_key_id.grid(row=1, column=1, padx=5, pady=5)
        self.aliyun_access_key_id.insert(0, self.api_configs['aliyun']['access_key_id'])
        
        tk.Label(aliyun_frame, text="Access Key Secret:", font=("微软雅黑", 9), bg='#f0f0f0').grid(row=2, column=0, sticky='w', pady=5)
        self.aliyun_access_key_secret = tk.Entry(aliyun_frame, width=40, font=("微软雅黑", 9), show="*")
        self.aliyun_access_key_secret.grid(row=2, column=1, padx=5, pady=5)
        self.aliyun_access_key_secret.insert(0, self.api_configs['aliyun']['access_key_secret'])
        
        # 讯飞API配置
        xunfei_frame = tk.LabelFrame(self.api_tab, text="讯飞语音API配置", font=("微软雅黑", 10), 
                                   bg='#f0f0f0', fg='#2c3e50', padx=10, pady=10)
        xunfei_frame.pack(fill='x', padx=20, pady=10)
        
        # 获取链接
        xunfei_link_label = tk.Label(xunfei_frame, text="获取API Key: https://www.xfyun.cn/services/online_tts", 
                                    font=("微软雅黑", 8), bg='#f0f0f0', fg='#3498db', cursor="hand2")
        xunfei_link_label.grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 10))
        xunfei_link_label.bind("<Button-1>", lambda e: self.open_url("https://www.xfyun.cn/services/online_tts"))
        
        tk.Label(xunfei_frame, text="App ID:", font=("微软雅黑", 9), bg='#f0f0f0').grid(row=1, column=0, sticky='w', pady=5)
        self.xunfei_app_id = tk.Entry(xunfei_frame, width=40, font=("微软雅黑", 9))
        self.xunfei_app_id.grid(row=1, column=1, padx=5, pady=5)
        self.xunfei_app_id.insert(0, self.api_configs['xunfei']['app_id'])
        
        tk.Label(xunfei_frame, text="API Key:", font=("微软雅黑", 9), bg='#f0f0f0').grid(row=2, column=0, sticky='w', pady=5)
        self.xunfei_api_key = tk.Entry(xunfei_frame, width=40, font=("微软雅黑", 9))
        self.xunfei_api_key.grid(row=2, column=1, padx=5, pady=5)
        self.xunfei_api_key.insert(0, self.api_configs['xunfei']['api_key'])
        
        tk.Label(xunfei_frame, text="API Secret:", font=("微软雅黑", 9), bg='#f0f0f0').grid(row=3, column=0, sticky='w', pady=5)
        self.xunfei_api_secret = tk.Entry(xunfei_frame, width=40, font=("微软雅黑", 9), show="*")
        self.xunfei_api_secret.grid(row=3, column=1, padx=5, pady=5)
        self.xunfei_api_secret.insert(0, self.api_configs['xunfei']['api_secret'])
        
        # 保存按钮
        save_button = tk.Button(self.api_tab, text="保存配置", font=("微软雅黑", 10), 
                               bg='#3498db', fg='white', width=15, height=1,
                               command=self.save_api_configs)
        save_button.pack(pady=20)
        
        # 说明文本
        info_label = tk.Label(self.api_tab, text="提示：配置API Key后，相应的语音引擎才能正常使用", 
                             font=("微软雅黑", 9), bg='#f0f0f0', fg='#e74c3c')
        info_label.pack(pady=5)
    
    def save_api_configs(self):
        """保存API配置"""
        try:
            # 保存百度配置
            self.api_configs['baidu']['api_key'] = self.baidu_api_key.get()
            self.api_configs['baidu']['secret_key'] = self.baidu_secret_key.get()
            
            # 保存阿里云配置
            self.api_configs['aliyun']['access_key_id'] = self.aliyun_access_key_id.get()
            self.api_configs['aliyun']['access_key_secret'] = self.aliyun_access_key_secret.get()
            
            # 保存讯飞配置
            self.api_configs['xunfei']['app_id'] = self.xunfei_app_id.get()
            self.api_configs['xunfei']['api_key'] = self.xunfei_api_key.get()
            self.api_configs['xunfei']['api_secret'] = self.xunfei_api_secret.get()
            
            # 更新语音引擎配置
            self.update_engine_configs()
            
            messagebox.showinfo("成功", "API配置已保存！")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")
    
    def update_engine_configs(self):
        """更新语音引擎配置"""
        try:
            # 更新百度引擎配置
            baidu_engine = self.engine_manager.get_engine('baidu')
            if baidu_engine:
                baidu_engine.api_key = self.api_configs['baidu']['api_key']
                baidu_engine.secret_key = self.api_configs['baidu']['secret_key']
            
            # 更新阿里云引擎配置
            aliyun_engine = self.engine_manager.get_engine('aliyun')
            if aliyun_engine:
                aliyun_engine.access_key_id = self.api_configs['aliyun']['access_key_id']
                aliyun_engine.access_key_secret = self.api_configs['aliyun']['access_key_secret']
            
            # 更新讯飞引擎配置
            xunfei_engine = self.engine_manager.get_engine('xunfei')
            if xunfei_engine:
                xunfei_engine.app_id = self.api_configs['xunfei']['app_id']
                xunfei_engine.api_key = self.api_configs['xunfei']['api_key']
                xunfei_engine.api_secret = self.api_configs['xunfei']['api_secret']
                
        except Exception as e:
            print(f"更新引擎配置失败: {e}")
    
    def open_url(self, url):
        """打开浏览器访问指定URL"""
        try:
            import webbrowser
            webbrowser.open(url)
        except Exception as e:
            messagebox.showerror("错误", f"无法打开浏览器: {str(e)}")
    
    def on_engine_changed(self, event):
        """当语音引擎改变时更新音色列表"""
        self.update_voice_styles()
    
    def update_voice_styles(self):
        """更新音色选择列表"""
        try:
            engine_name = self.voice_var.get()
            print(f"正在更新音色列表，引擎: {engine_name}")
            
            voices = self.engine_manager.get_engine_voices(engine_name)
            print(f"获取到的音色列表: {voices}")
            
            if voices:
                # 构建显示名称列表
                voice_names = []
                for voice in voices:
                    if isinstance(voice, dict) and 'name' in voice:
                        voice_names.append(voice['name'])
                    elif isinstance(voice, str):
                        voice_names.append(voice)
                    else:
                        voice_names.append(str(voice))
                
                print(f"处理后的音色名称: {voice_names}")
                
                # 检查是否真的有音色
                if voice_names and len(voice_names) > 0:
                    self.voice_style_combo['values'] = voice_names
                    self.voice_style_var.set(voice_names[0])
                    print(f"设置默认音色: {voice_names[0]}")
                else:
                    # 如果没有音色，使用默认值
                    self.voice_style_combo['values'] = ['默认']
                    self.voice_style_var.set('默认')
                    print("音色列表为空，使用默认值")
            else:
                print("没有获取到音色列表，使用默认值")
                self.voice_style_combo['values'] = ['默认']
                self.voice_style_var.set('默认')
                
        except Exception as e:
            print(f"更新音色列表失败: {e}")
            self.voice_style_combo['values'] = ['默认']
            self.voice_style_var.set('默认')
    
    def setup_ui(self):
        """设置用户界面"""
        # 顶部标签栏
        self.setup_tab_control()
        
        # 主功能标签页内容
        self.setup_main_tab()
    
    def setup_main_tab(self):
        """设置主功能标签页内容"""
        # 标题
        title_label = tk.Label(self.main_tab, text="配音软件", font=("微软雅黑", 24, "bold"), 
                              bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=10)
        
        # 输入区域框架
        input_frame = tk.Frame(self.main_tab, bg='#f0f0f0')
        input_frame.pack(fill='x', padx=20, pady=10)
        
        # 文本输入标签
        text_label = tk.Label(input_frame, text="输入文本:", font=("微软雅黑", 12), 
                             bg='#f0f0f0', fg='#34495e')
        text_label.grid(row=0, column=0, sticky='w', pady=5)
        
        # 文本输入框
        self.text_input = tk.Text(input_frame, height=10, width=70, font=("微软雅黑", 11),
                                 wrap='word', relief='solid', bd=1)
        self.text_input.grid(row=1, column=0, columnspan=3, sticky='ew', pady=5)
        
        # 控制面板
        control_frame = tk.Frame(self.main_tab, bg='#f0f0f0')
        control_frame.pack(fill='x', padx=20, pady=10)
        
        # 语音引擎选择
        voice_label = tk.Label(control_frame, text="语音引擎:", font=("微软雅黑", 10), 
                              bg='#f0f0f0', fg='#34495e')
        voice_label.grid(row=0, column=0, sticky='w', padx=5)
        
        self.voice_var = tk.StringVar(value="edge")
        voice_combo = ttk.Combobox(control_frame, textvariable=self.voice_var, 
                                  values=["edge", "google", "local", "baidu", "aliyun", "xunfei"], state="readonly", width=10)
        voice_combo.grid(row=0, column=1, padx=5)
        voice_combo.bind('<<ComboboxSelected>>', self.on_engine_changed)
        
        # 音色选择
        voice_style_label = tk.Label(control_frame, text="音色:", font=("微软雅黑", 10), 
                                    bg='#f0f0f0', fg='#34495e')
        voice_style_label.grid(row=0, column=2, sticky='w', padx=20)
        
        self.voice_style_var = tk.StringVar()
        self.voice_style_combo = ttk.Combobox(control_frame, textvariable=self.voice_style_var,
                                             state='readonly', width=20)
        self.voice_style_combo.grid(row=0, column=3, padx=5)
        
        # 语速控制
        speed_label = tk.Label(control_frame, text="语速:", font=("微软雅黑", 10), 
                              bg='#f0f0f0', fg='#34495e')
        speed_label.grid(row=1, column=0, sticky='w', padx=5, pady=10)
        
        self.speed_var = tk.IntVar(value=150)
        speed_scale = tk.Scale(control_frame, from_=50, to=300, variable=self.speed_var, 
                              orient='horizontal', length=150, showvalue=True)
        speed_scale.grid(row=1, column=1, columnspan=2, padx=5, pady=10)
        
        # 音量控制
        volume_label = tk.Label(control_frame, text="音量:", font=("微软雅黑", 10), 
                               bg='#f0f0f0', fg='#34495e')
        volume_label.grid(row=1, column=3, sticky='w', padx=20, pady=10)
        
        self.volume_var = tk.DoubleVar(value=0.8)
        volume_scale = tk.Scale(control_frame, from_=0.1, to=1.0, variable=self.volume_var, 
                               orient='horizontal', length=150, resolution=0.1, showvalue=True)
        volume_scale.grid(row=1, column=4, columnspan=2, padx=5, pady=10)
        
        # 初始化音色列表
        self.update_voice_styles()
        
        # 按钮区域
        button_frame = tk.Frame(self.main_tab, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        # 试听按钮（带切换功能）
        self.preview_btn = tk.Button(button_frame, text="试听", font=("微软雅黑", 12), 
                                    bg='#3498db', fg='white', width=10, height=2,
                                    command=self.toggle_preview)
        self.preview_btn.grid(row=0, column=0, padx=10)
        
        # 生成MP3按钮
        self.generate_btn = tk.Button(button_frame, text="生成MP3", font=("微软雅黑", 12), 
                                     bg='#27ae60', fg='white', width=10, height=2,
                                     command=self.generate_mp3)
        self.generate_btn.grid(row=0, column=1, padx=10)
        
        # 试听状态控制
        self.is_previewing = False
        self.preview_thread = None
        
        # 状态显示
        self.status_var = tk.StringVar(value="就绪")
        status_label = tk.Label(self.main_tab, textvariable=self.status_var, font=("微软雅黑", 10), 
                               bg='#f0f0f0', fg='#7f8c8d')
        status_label.pack(pady=10)
        
        # 进度条
        self.progress = ttk.Progressbar(self.main_tab, mode='indeterminate')
        self.progress.pack(fill='x', padx=20, pady=5)
    
    def toggle_preview(self):
        """切换试听状态 - 点击试听开始，再次点击停止"""
        if self.is_previewing:
            self.stop_preview()
        else:
            self.preview_audio()
    
    def preview_audio(self):
        """开始试听"""
        text = self.text_input.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("警告", "请输入要转换的文本")
            return
        
        if len(text) > 2000:
            messagebox.showwarning("警告", "试听文本过长，请控制在2000字以内")
            return
        
        # 设置试听状态
        self.is_previewing = True
        self.preview_btn.config(text="停止", bg='#e74c3c')
        self.status_var.set("正在试听...")
        
        # 在新线程中执行试听
        self.preview_thread = threading.Thread(target=self._preview_thread, args=(text,))
        self.preview_thread.daemon = True
        self.preview_thread.start()
    
    def stop_preview(self):
        """停止试听"""
        if self.is_previewing:
            self.is_previewing = False
            self.preview_btn.config(text="试听", bg='#3498db')
            self.status_var.set("试听已停止")
            
            # 停止进度条
            self.progress.stop()
            
            # 这里可以添加停止语音播放的逻辑
            # 由于不同引擎的停止方式不同，这里先简单处理
            print("试听已停止")
    
    def _preview_thread(self, text):
        """试听线程"""
        try:
            # 在主线程中更新GUI
            self.root.after(0, lambda: self.progress.start())
            self.root.after(0, lambda: self.status_var.set("正在生成试听..."))
            
            # 设置引擎
            self.engine_manager.set_engine(self.voice_var.get())
            
            # 获取音色参数
            voice_params = {}
            selected_voice_name = self.voice_style_var.get()
            
            if self.voice_var.get() == 'edge':
                # 对于Edge TTS，需要传递音色ID
                voices = self.engine_manager.get_engine_voices('edge')
                for voice in voices:
                    if voice.get('name') == selected_voice_name:
                        voice_params['voice_id'] = voice.get('id', 'zh-CN-XiaoxiaoNeural')
                        break
            elif self.voice_var.get() == 'local':
                # 对于本地引擎，传递音色ID
                voices = self.engine_manager.get_engine_voices('local')
                for voice in voices:
                    if voice.get('name') == selected_voice_name:
                        voice_params['voice_id'] = voice.get('id')
                        break
            
            # 检查是否被停止
            if not self.is_previewing:
                return
            
            # 使用引擎管理器进行试听
            self.engine_manager.text_to_speech(
                text=text,
                lang='zh-cn',
                rate=self.speed_var.get(),
                volume=self.volume_var.get(),
                **voice_params
            )
            
            # 检查是否被停止
            if not self.is_previewing:
                return
            
            self.root.after(0, lambda: self.status_var.set("试听完成"))
            
        except Exception as e:
            # 检查是否被停止
            if not self.is_previewing:
                return
                
            error_msg = str(e)
            if "Google TTS" in error_msg:
                # 如果是Google TTS失败，建议切换到Edge TTS
                error_msg = f"Google TTS连接失败，请尝试切换到Edge TTS引擎\n\n错误详情: {error_msg}"
            
            # 在主线程中显示错误消息
            self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            self.root.after(0, lambda: self.status_var.set("试听失败"))
        finally:
            # 重置试听状态
            if self.is_previewing:
                self.is_previewing = False
                self.root.after(0, lambda: self.preview_btn.config(text="试听", bg='#3498db'))
            self.root.after(0, lambda: self.progress.stop())
    
    def generate_mp3(self):
        """生成MP3文件"""
        text = self.text_input.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("警告", "请输入要转换的文本")
            return
        
        # 选择保存位置
        file_path = filedialog.asksaveasfilename(
            defaultextension=".mp3",
            filetypes=[("MP3文件", "*.mp3"), ("所有文件", "*.*")],
            title="保存MP3文件"
        )
        
        if not file_path:
            return
        
        # 在新线程中执行生成
        thread = threading.Thread(target=self._generate_thread, args=(text, file_path))
        thread.daemon = True
        thread.start()
    
    def _generate_thread(self, text, file_path):
        """生成线程"""
        try:
            # 在主线程中更新GUI
            self.root.after(0, lambda: self.progress.start())
            self.root.after(0, lambda: self.status_var.set("正在生成MP3文件..."))
            self.root.after(0, lambda: self.generate_btn.config(state='disabled'))
            
            # 设置引擎
            self.engine_manager.set_engine(self.voice_var.get())
            
            # 获取音色参数
            voice_params = {}
            selected_voice_name = self.voice_style_var.get()
            
            if self.voice_var.get() == 'edge':
                # 对于Edge TTS，需要传递音色ID
                voices = self.engine_manager.get_engine_voices('edge')
                for voice in voices:
                    if voice.get('name') == selected_voice_name:
                        voice_params['voice_id'] = voice.get('id', 'zh-CN-XiaoxiaoNeural')
                        break
            elif self.voice_var.get() == 'local':
                # 对于本地引擎，传递音色ID
                voices = self.engine_manager.get_engine_voices('local')
                for voice in voices:
                    if voice.get('name') == selected_voice_name:
                        voice_params['voice_id'] = voice.get('id')
                        break
            
            # 使用引擎管理器生成语音文件
            self.engine_manager.text_to_speech(
                text=text,
                output_file=file_path,
                lang='zh-cn',
                rate=self.speed_var.get(),
                volume=self.volume_var.get(),
                **voice_params
            )
            
            # 在主线程中显示成功消息
            self.root.after(0, lambda: self.status_var.set("MP3文件生成成功!"))
            self.root.after(0, lambda: messagebox.showinfo("成功", f"MP3文件已保存到:\n{file_path}"))
            
        except Exception as e:
            error_msg = str(e)
            if "Google TTS" in error_msg:
                # 如果是Google TTS失败，建议切换到Edge TTS
                error_msg = f"Google TTS连接失败，请尝试切换到Edge TTS引擎\n\n错误详情: {error_msg}"
            
            # 在主线程中显示错误消息
            self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            self.root.after(0, lambda: self.status_var.set("生成失败"))
        finally:
            self.root.after(0, lambda: self.progress.stop())
            self.root.after(0, lambda: self.generate_btn.config(state='normal'))

def main():
    root = tk.Tk()
    app = VoiceGeneratorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()