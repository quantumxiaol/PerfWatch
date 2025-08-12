#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sudo .venv/bin/python monitor_in_terminal.py
python monitor_in_terminal.py
python monitor_in_terminal.py --show-processes --top-n 5

"""

from PerfWatch.info_get.monitor import collect_system_info
from PerfWatch.info_get.gpu import init_gpu,get_top_gpu_processes
from PerfWatch.config import config
import os
import time
import argparse

time_flash = config.terminal_time_flash

def clear_screen():
    os.system('clear' if os.name != 'nt' else 'cls')

def print_gpu_info(gpu_list):
    if not gpu_list:
        print("❌ 未检测到 NVIDIA GPU 或驱动未安装")
        return

    for gpu in gpu_list:
        if 'error' in gpu:
            print(f"❌ GPU 错误: {gpu['error']}")
            continue
        print(f"  🟩 GPU {gpu['id']} : {gpu['name']}")
        print(f"     显存: {gpu['memory_used']:.2f}GB / {gpu['memory_total']:.2f}GB ({gpu['memory_used']/gpu['memory_total']*100:.1f}%)")
        print(f"     使用率: GPU {gpu['gpu_util']}% | 显存 {gpu['mem_util']}% | 温度 {gpu['temperature']}°C")
        print()

def print_top_gpu_processes(top_procs):
    if not top_procs:
        print("没有找到占用显存的进程。")
        return
    
    print("📊 显存占用最高的进程：")
    for i, p in enumerate(top_procs, 1):
        print(f"{i}. {p['name']} (PID: {p['pid']}) - {p['memory_mb']} MB (GPU {p['gpu_id']})")


def main(show_processes=False, top_n=5):
    if not init_gpu():
        print("⚠️ GPU 监控不可用")

    time.sleep(0.5)
    print("\033[?25l", end="", flush=True)  # 可选：隐藏光标

    try:
        while True:
            info = collect_system_info()
            gpu_list = info['gpu']
            
            # 回到起始位置并清除旧内容
            print(f"\033[H\033[J", end="")  # 回到左上角 + 清除屏幕

            # 重新绘制整个界面（推荐：结构清晰，避免错位）
            print("=" * 60)
            print("           🖥️  Linux 系统资源监控")
            print("=" * 60)

            # CPU
            print(f"📊 CPU 使用率: {info['cpu']['percent']:>4.1f}% ({info['cpu']['count']} 核)")

            # 内存
            mem = info['memory']
            print(f"🧠 内存使用: {mem['used']:>6.2f}GB / {mem['total']:>6.2f}GB ({mem['percent']:>5.1f}%)")

            # 网络
            net = info['network']
            print(f"🌐 网络流量: ↑ {net['upload_mb']:>6.2f} MB/s | ↓ {net['download_mb']:>6.2f} MB/s")

            # GPU
            print(f"🎮 GPU 状态:")
            if not gpu_list:
                print(f"❌ 未检测到 NVIDIA GPU 或驱动未安装")
            else:
                print_gpu_info(gpu_list)
            
            # 如果需要显示进程信息
            if show_processes:
                top_procs = get_top_gpu_processes(top_n)
                print_top_gpu_processes(top_procs)

            # 时间和退出提示
            print(f"🕒 更新时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"按 Ctrl+C 退出...")

            time.sleep(time_flash)

    except KeyboardInterrupt:
        print("\n👋 监控已停止，再见！")
    finally:
        print("\033[?25h", end="", flush=True)  # 恢复光标显示

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Linux 系统资源监控工具")
    parser.add_argument('--show-processes', action='store_true', help='显示占用显存最多的进程')
    parser.add_argument('--top-n', type=int, default=5, help='显示前 n 个进程，默认为 5')
    
    args = parser.parse_args()
    
    main(show_processes=args.show_processes, top_n=args.top_n)