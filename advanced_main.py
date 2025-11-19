#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级配音软件 - 支持批量处理和更多自定义选项

版权所有 (C) BH2VLF
本软件为开源软件，遵循MIT许可证
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import threading
import json
from datetime import datetime
from voice_engine import VoiceEngineManager
from config import Config

class AdvancedVoiceGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("高级配音软件")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f5f5f5')
        
        # 初始化配置和引擎
        self.config = Config()
        self.engine_manager = VoiceEngineManager()
        
        # 批量处理队列
        self.batch_queue = []
        self.is_processing = False
        
        self.setup_ui()
        self.load_config_to_ui()
    
    def setup_ui(self):
        """设置高级用户界面"""
        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 创建标签页
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill='both', expand=True)
        
        # 单文件转换标签页
        single_tab = ttk.Frame(notebook)
        notebook.add(single_tab, text="单文件转换")
        
        # 批量处理标签页
        batch_tab = ttk.Frame(notebook)
        notebook.add(batch_tab, text="批量处理")
        
        # 设置标签页
        settings_tab = ttk.Frame(notebook)
        notebook.add(settings_tab, text="设置")
        
        self.setup_single_tab(single_tab)
        self.setup_batch_tab(batch_tab)
        self.setup_settings_tab(settings_tab)
    
    def setup_single_tab(self, parent):
        """设置单文件转换界面"""
        # 文本输入区域
        text_frame = ttk.LabelFrame(parent, text="文本输入", padding=10)
        text_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # 文本输入框
        self.text_input = scrolledtext.ScrolledText(text_frame, height=12, 
                                                   font=("微软雅黑", 11), wrap='word')
        self.text_input.pack(fill='both', expand=True)
        
        # 控制面板
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill='x', padx=5, pady=5)
        
        # 语音引擎选择
        ttk.Label(control_frame, text="语音引擎:").grid(row=0, column=0, sticky='w', padx=5)
        self.engine_var = tk.StringVar(value=self.config.get('voice_engine', 'google'))
        engine_combo = ttk.Combobox(control_frame, textvariable=self.engine_var,
                                   values=['google', 'local'], state='readonly', width=10)
        engine_combo.grid(row=0, column=1, padx=5)
        
        # 语言选择
        ttk.Label(control_frame, text="语言:").grid(row=0, column=2, sticky='w', padx=20)
        self.lang_var = tk.StringVar(value=self.config.get('language', 'zh-cn'))
        lang_combo = ttk.Combobox(control_frame, textvariable=self.lang_var,
                                 values=['zh-cn', 'en'], state='readonly', width=10)
        lang_combo.grid(row=0, column=3, padx=5)
        
        # 语速控制
        ttk.Label(control_frame, text="语速:").grid(row=0, column=4, sticky='w', padx=20)
        self.speed_var = tk.IntVar(value=self.config.get('speech_rate', 150))
        speed_scale = tk.Scale(control_frame, from_=50, to=300, variable=self.speed_var,
                              orient='horizontal', length=150, showvalue=True)
        speed_scale.grid(row=0, column=5, padx=5)
        
        # 按钮区域
        button_frame = ttk.Frame(parent)
        button_frame.pack(pady=10)
        
        self.preview_btn = ttk.Button(button_frame, text="试听", 
                                     command=self.preview_audio)
        self.preview_btn.pack(side='left', padx=5)
        
        self.generate_btn = ttk.Button(button_frame, text="生成MP3", 
                                     command=self.generate_mp3)
        self.generate_btn.pack(side='left', padx=5)
        
        # 状态显示
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(parent, textvariable=self.status_var)
        status_label.pack(pady=5)
        
        self.progress = ttk.Progressbar(parent, mode='indeterminate')
        self.progress.pack(fill='x', pady=5)
    
    def setup_batch_tab(self, parent):
        """设置批量处理界面"""
        # 批量输入区域
        batch_frame = ttk.LabelFrame(parent, text="批量文本输入", padding=10)
        batch_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # 批量文本输入框
        self.batch_input = scrolledtext.ScrolledText(batch_frame, height=10,
                                                   font=("微软雅黑", 10), wrap='word')
        self.batch_input.pack(fill='both', expand=True)
        
        # 批量处理说明
        help_text = "每行一个文本片段，将分别生成独立的MP3文件"
        help_label = ttk.Label(batch_frame, text=help_text, foreground='gray')
        help_label.pack(pady=5)
        
        # 批量控制面板
        batch_control_frame = ttk.Frame(parent)
        batch_control_frame.pack(fill='x', padx=5, pady=5)
        
        # 输出目录选择
        ttk.Label(batch_control_frame, text="输出目录:").grid(row=0, column=0, sticky='w', padx=5)
        self.output_dir_var = tk.StringVar(value=self.config.get('output_dir', 'output'))
        output_entry = ttk.Entry(batch_control_frame, textvariable=self.output_dir_var, width=30)
        output_entry.grid(row=0, column=1, padx=5)
        
        browse_btn = ttk.Button(batch_control_frame, text="浏览", 
                               command=self.browse_output_dir)
        browse_btn.grid(row=0, column=2, padx=5)
        
        # 文件名前缀
        ttk.Label(batch_control_frame, text="文件名前缀:").grid(row=0, column=3, sticky='w', padx=20)
        self.prefix_var = tk.StringVar(value="audio_")
        prefix_entry = ttk.Entry(batch_control_frame, textvariable=self.prefix_var, width=15)
        prefix_entry.grid(row=0, column=4, padx=5)
        
        # 批量处理按钮
        batch_button_frame = ttk.Frame(parent)
        batch_button_frame.pack(pady=10)
        
        self.batch_generate_btn = ttk.Button(batch_button_frame, text="开始批量处理",
                                           command=self.start_batch_processing)
        self.batch_generate_btn.pack(side='left', padx=5)
        
        self.batch_stop_btn = ttk.Button(batch_control_frame, text="停止",
                                        command=self.stop_batch_processing,
                                        state='disabled')
        self.batch_stop_btn.grid(row=0, column=5, padx=5)
        
        # 批量处理状态
        self.batch_status_var = tk.StringVar(value="等待批量处理")
        batch_status_label = ttk.Label(parent, textvariable=self.batch_status_var)
        batch_status_label.pack(pady=5)
        
        self.batch_progress = ttk.Progressbar(parent, mode='determinate')
        self.batch_progress.pack(fill='x', pady=5)
        
        # 处理日志
        log_frame = ttk.LabelFrame(parent, text="处理日志", padding=10)
        log_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8,
                                                 font=("Consolas", 9))
        self.log_text.pack(fill='both', expand=True)
        self.log_text.config(state='disabled')
    
    def setup_settings_tab(self, parent):
        """设置界面"""
        settings_frame = ttk.Frame(parent)
        settings_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 常规设置
        general_frame = ttk.LabelFrame(settings_frame, text="常规设置", padding=10)
        general_frame.pack(fill='x', pady=5)
        
        # 默认输出目录
        ttk.Label(general_frame, text="默认输出目录:").grid(row=0, column=0, sticky='w', pady=5)
        self.default_output_var = tk.StringVar(value=self.config.get('output_dir', 'output'))
        default_output_entry = ttk.Entry(general_frame, textvariable=self.default_output_var, width=40)
        default_output_entry.grid(row=0, column=1, padx=5, pady=5)
        
        default_browse_btn = ttk.Button(general_frame, text="浏览",
                                       command=self.browse_default_output)
        default_browse_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # 自动播放
        self.auto_play_var = tk.BooleanVar(value=self.config.get('auto_play', False))
        auto_play_check = ttk.Checkbutton(general_frame, text="生成后自动播放",
                                          variable=self.auto_play_var)
        auto_play_check.grid(row=1, column=0, columnspan=2, sticky='w', pady=5)
        
        # 引擎设置
        engine_frame = ttk.LabelFrame(settings_frame, text="引擎设置", padding=10)
        engine_frame.pack(fill='x', pady=5)
        
        # 测试引擎
        ttk.Label(engine_frame, text="测试语音引擎:").grid(row=0, column=0, sticky='w', pady=5)
        
        test_google_btn = ttk.Button(engine_frame, text="测试Google引擎",
                                   command=lambda: self.test_engine('google'))
        test_google_btn.grid(row=0, column=1, padx=5, pady=5)
        
        test_local_btn = ttk.Button(engine_frame, text="测试本地引擎",
                                   command=lambda: self.test_engine('local'))
        test_local_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # 保存设置按钮
        save_frame = ttk.Frame(settings_frame)
        save_frame.pack(pady=20)
        
        save_btn = ttk.Button(save_frame, text="保存设置", command=self.save_settings)
        save_btn.pack(side='left', padx=5)
        
        reset_btn = ttk.Button(save_frame, text="恢复默认", command=self.reset_settings)
        reset_btn.pack(side='left', padx=5)
    
    def load_config_to_ui(self):
        """将配置加载到UI"""
        # 单文件转换设置
        self.engine_var.set(self.config.get('voice_engine', 'google'))
        self.lang_var.set(self.config.get('language', 'zh-cn'))
        self.speed_var.set(self.config.get('speech_rate', 150))
        
        # 批量处理设置
        self.output_dir_var.set(self.config.get('output_dir', 'output'))
        
        # 常规设置
        self.default_output_var.set(self.config.get('output_dir', 'output'))
        self.auto_play_var.set(self.config.get('auto_play', False))
    
    def preview_audio(self):
        """试听功能"""
        text = self.text_input.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("警告", "请输入要转换的文本")
            return
        
        if len(text) > 2000:
            messagebox.showwarning("警告", "试听文本过长，请控制在2000字以内")
            return
        
        thread = threading.Thread(target=self._preview_thread, args=(text,))
        thread.daemon = True
        thread.start()
    
    def _preview_thread(self, text):
        """试听线程"""
        try:
            self.progress.start()
            self.status_var.set("正在生成试听...")
            self.preview_btn.config(state='disabled')
            
            # 使用引擎管理器
            self.engine_manager.text_to_speech(
                text=text,
                lang=self.lang_var.get(),
                rate=self.speed_var.get()
            )
            
            self.status_var.set("试听完成")
            
        except Exception as e:
            messagebox.showerror("错误", f"试听失败: {str(e)}")
            self.status_var.set("试听失败")
        finally:
            self.progress.stop()
            self.preview_btn.config(state='normal')
    
    def generate_mp3(self):
        """生成MP3文件"""
        text = self.text_input.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("警告", "请输入要转换的文本")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".mp3",
            filetypes=[("MP3文件", "*.mp3")],
            title="保存MP3文件",
            initialdir=self.config.get('output_dir', 'output')
        )
        
        if not file_path:
            return
        
        thread = threading.Thread(target=self._generate_thread, args=(text, file_path))
        thread.daemon = True
        thread.start()
    
    def _generate_thread(self, text, file_path):
        """生成线程"""
        try:
            self.progress.start()
            self.status_var.set("正在生成MP3文件...")
            self.generate_btn.config(state='disabled')
            
            # 设置引擎
            self.engine_manager.set_engine(self.engine_var.get())
            
            # 生成语音
            self.engine_manager.text_to_speech(
                text=text,
                output_file=file_path,
                lang=self.lang_var.get(),
                rate=self.speed_var.get()
            )
            
            self.status_var.set("MP3文件生成成功!")
            messagebox.showinfo("成功", f"MP3文件已保存到:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("错误", f"生成失败: {str(e)}")
            self.status_var.set("生成失败")
        finally:
            self.progress.stop()
            self.generate_btn.config(state='normal')
    
    def browse_output_dir(self):
        """浏览输出目录"""
        directory = filedialog.askdirectory(title="选择输出目录")
        if directory:
            self.output_dir_var.set(directory)
    
    def browse_default_output(self):
        """浏览默认输出目录"""
        directory = filedialog.askdirectory(title="选择默认输出目录")
        if directory:
            self.default_output_var.set(directory)
    
    def start_batch_processing(self):
        """开始批量处理"""
        text = self.batch_input.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning("警告", "请输入批量处理的文本")
            return
        
        # 分割文本为多行
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if not lines:
            messagebox.showwarning("警告", "没有有效的文本行")
            return
        
        # 检查输出目录
        output_dir = self.output_dir_var.get()
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 设置处理队列
        self.batch_queue = lines
        self.is_processing = True
        
        # 更新UI状态
        self.batch_generate_btn.config(state='disabled')
        self.batch_stop_btn.config(state='normal')
        self.batch_progress.config(maximum=len(lines))
        self.batch_progress['value'] = 0
        
        # 开始处理
        thread = threading.Thread(target=self._batch_process_thread)
        thread.daemon = True
        thread.start()
    
    def _batch_process_thread(self):
        """批量处理线程"""
        total = len(self.batch_queue)
        success_count = 0
        
        for i, text in enumerate(self.batch_queue):
            if not self.is_processing:
                break
            
            try:
                # 生成文件名
                timestamp = datetime.now().strftime("%H%M%S")
                filename = f"{self.prefix_var.get()}{i+1:03d}_{timestamp}.mp3"
                file_path = os.path.join(self.output_dir_var.get(), filename)
                
                # 更新状态
                self.batch_status_var.set(f"正在处理第 {i+1}/{total} 个文件...")
                
                # 生成语音
                self.engine_manager.set_engine(self.engine_var.get())
                self.engine_manager.text_to_speech(
                    text=text,
                    output_file=file_path,
                    lang=self.lang_var.get(),
                    rate=self.speed_var.get()
                )
                
                success_count += 1
                self._add_log(f"✓ 成功生成: {filename}")
                
            except Exception as e:
                self._add_log(f"✗ 失败: 第{i+1}个文件 - {str(e)}")
            
            # 更新进度
            self.batch_progress['value'] = i + 1
            self.root.update_idletasks()
        
        # 处理完成
        self.is_processing = False
        self.batch_generate_btn.config(state='normal')
        self.batch_stop_btn.config(state='disabled')
        self.batch_status_var.set(f"批量处理完成: {success_count}/{total} 成功")
    
    def stop_batch_processing(self):
        """停止批量处理"""
        self.is_processing = False
        self.batch_status_var.set("批量处理已停止")
    
    def _add_log(self, message):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        self.log_text.config(state='normal')
        self.log_text.insert('end', log_message)
        self.log_text.see('end')
        self.log_text.config(state='disabled')
    
    def test_engine(self, engine_name):
        """测试引擎"""
        try:
            if self.engine_manager.test_engine(engine_name):
                messagebox.showinfo("测试结果", f"{engine_name}引擎测试成功!")
            else:
                messagebox.showerror("测试结果", f"{engine_name}引擎测试失败!")
        except Exception as e:
            messagebox.showerror("测试错误", f"测试时发生错误: {str(e)}")
    
    def save_settings(self):
        """保存设置"""
        try:
            self.config.set('voice_engine', self.engine_var.get())
            self.config.set('language', self.lang_var.get())
            self.config.set('speech_rate', self.speed_var.get())
            self.config.set('output_dir', self.default_output_var.get())
            self.config.set('auto_play', self.auto_play_var.get())
            
            messagebox.showinfo("成功", "设置已保存!")
        except Exception as e:
            messagebox.showerror("错误", f"保存设置失败: {str(e)}")
    
    def reset_settings(self):
        """恢复默认设置"""
        if messagebox.askyesno("确认", "确定要恢复默认设置吗?"):
            self.config = Config()
            self.load_config_to_ui()
            messagebox.showinfo("成功", "设置已恢复默认值!")

def main():
    root = tk.Tk()
    app = AdvancedVoiceGeneratorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()