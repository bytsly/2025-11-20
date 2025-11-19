1#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音软件启动脚本
提供简单和高级两个版本的启动选项

版权所有 (C) BH2VLF
本软件为开源软件，遵循MIT许可证
"""

import os
import sys
import subprocess

def check_dependencies():
    """检查依赖是否已安装"""
    required_packages = ['pyttsx3', 'gtts', 'pydub']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies():
    """安装依赖包"""
    print("正在安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("依赖包安装完成!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"安装依赖包失败: {e}")
        return False

def show_menu():
    """显示启动菜单"""
    print("=" * 50)
    print("           配音软件 - 文本转MP3工具")
    print("=" * 50)
    print("1. 启动简单版本 (适合初学者)")
    print("2. 启动高级版本 (支持批量处理)")
    print("3. 检查依赖包")
    print("4. 安装依赖包")
    print("5. 退出")
    print("=" * 50)

def main():
    """主函数"""
    while True:
        show_menu()
        choice = input("请选择操作 (1-5): ").strip()
        
        if choice == '1':
            # 启动简单版本
            try:
                from main import main as simple_main
                print("启动简单版本...")
                simple_main()
            except ImportError as e:
                print(f"启动失败: {e}")
                print("请先安装依赖包")
        
        elif choice == '2':
            # 启动高级版本
            try:
                from advanced_main import main as advanced_main
                print("启动高级版本...")
                advanced_main()
            except ImportError as e:
                print(f"启动失败: {e}")
                print("请先安装依赖包")
        
        elif choice == '3':
            # 检查依赖
            missing = check_dependencies()
            if missing:
                print(f"缺少以下依赖包: {', '.join(missing)}")
                print("请选择选项4进行安装")
            else:
                print("所有依赖包都已安装!")
        
        elif choice == '4':
            # 安装依赖
            if install_dependencies():
                print("安装成功!")
            else:
                print("安装失败，请手动运行: pip install -r requirements.txt")
        
        elif choice == '5':
            print("感谢使用配音软件!")
            break
        
        else:
            print("无效选择，请重新输入")
        
        input("\n按回车键继续...")

if __name__ == "__main__":
    main()