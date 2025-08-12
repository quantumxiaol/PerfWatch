#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
定时采集系统信息，并发送到飞书机器人
使用APScheduler 实现周期发送

python monitor_sender.py 

"""

import time
import os
from datetime import datetime
import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.executors.pool import ThreadPoolExecutor

from PerfWatch.info_get.monitor import collect_system_info
from PerfWatch.info_get.gpu import get_top_gpu_processes,init_gpu

from PerfWatch.feishu.feishu_robot import send_to_feishu_webhook
from PerfWatch.config import config

TOP_N=config.top_num_gpu_processes
interval_minutes=config.interval_minutes

logging.basicConfig(
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)
def format_system_info(info, top_n=3):
    """格式化为飞书可读的消息"""
    cpu = info['cpu']
    mem = info['memory']
    net = info['network']
    gpu_list = info['gpu']

    message = " **【服务器监控日报】**\n"
    message += f" 主机: {os.uname().nodename}\n"
    message += f" 时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"

    message += f" CPU 使用率: {cpu['percent']:.1f}%\n"
    message += f" 内存使用: {mem['used']:.2f}GB / {mem['total']:.2f}GB ({mem['percent']:.1f}%)\n"
    message += f" 上传: {net['upload_mb']:.2f} MB/s |  下载: {net['download_mb']:.2f} MB/s\n\n"

    if gpu_list:
        message += " GPU 状态:\n"
        for gpu in gpu_list:
            if 'error' not in gpu:
                message += f"  • GPU{gpu['id']} {gpu['name']} | {gpu['memory_used']:.2f}GB/{gpu['memory_total']:.2f}GB "
                message += f"| GPU {gpu['gpu_util']}% | 显存 {gpu['mem_util']}% | {gpu['temperature']}°C\n"
            else:
                message += f"  • GPU{gpu['id']}: 错误 - {gpu['error']}\n"

        # 获取前 N 个进程
        top_procs = get_top_gpu_processes(top_n)
        if top_procs:
            message += f"\n 显存占用 Top {len(top_procs)} 进程:\n"
            for p in top_procs:
                message += f"  • {p['script_path']} (PID:{p['pid']}) - {p['memory_mb']}MB (GPU{p['gpu_id']})\n"
    else:
        message += " GPU: 未检测到\n"

    message += "\n---\n Perf Watch 自动报告"

    return message

def format_system_info(info, top_n=3):
    """格式化为飞书可读的消息"""
    cpu = info['cpu']
    mem = info['memory']
    net = info['network']
    gpu_list = info['gpu']

    message = " **【服务器监控日报】**\n"
    message += f" 主机: {os.uname().nodename}\n"
    message += f" 时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"

    message += f" CPU 使用率: {cpu['percent']:.1f}%\n"
    message += f" 内存使用: {mem['used']:.2f}GB / {mem['total']:.2f}GB ({mem['percent']:.1f}%)\n"
    message += f" 上传: {net['upload_mb']:.2f} MB/s |  下载: {net['download_mb']:.2f} MB/s\n\n"

    if gpu_list:
        message += " GPU 状态:\n"
        for gpu in gpu_list:
            if 'error' not in gpu:
                message += f"  • GPU{gpu['id']} {gpu['name']} | {gpu['memory_used']:.2f}GB/{gpu['memory_total']:.2f}GB "
                message += f"| GPU {gpu['gpu_util']}% | 显存 {gpu['mem_util']}% | {gpu['temperature']}°C\n"
            else:
                message += f"  • GPU{gpu['id']}: 错误 - {gpu['error']}\n"

        # 获取前 N 个进程
        top_procs = get_top_gpu_processes(top_n)
        if top_procs:
            message += f"\n 显存占用 Top {len(top_procs)} 进程:\n"
            for p in top_procs:
                message += f"  • {p['script_path']} (PID:{p['pid']}) - {p['memory_mb']}MB (GPU{p['gpu_id']})\n"
    else:
        message += " GPU: 未检测到\n"

    message += "\n---\n Perf Watch 自动报告"

    return message


def job_function():
    """定时任务执行的主函数"""
    try:
        if not init_gpu():
            logger.warning("GPU 初始化失败，跳过本次采集")
            return

        # 1. 采集信息
        info = collect_system_info()

        # 2. 格式化
        msg = format_system_info(info, top_n=TOP_N)

        # 3. 发送
        success = send_to_feishu_webhook(msg)

        if success:
            logger.info("✅ 已发送监控报告")
        else:
            logger.error("❌ 发送飞书消息失败")

    except Exception as e:
        logger.exception(f"❌ 脚本异常: {str(e)}")
        try:
            send_to_feishu_webhook(f"⚠️ 监控脚本出错: {str(e)}")
        except Exception as ne:
            logger.error(f"❌ 发送错误通知也失败: {ne}")


def main():
    scheduler = BlockingScheduler(executors={
        'default': ThreadPoolExecutor(1)
    })
    job_function()
    # 每 interval_minutes 分钟执行一次的任务
    scheduler.add_job(
        func=job_function,
        trigger="interval",
        minutes=interval_minutes,
        id='system_monitor_job',
        max_instances=1,  # 防止并发运行
        misfire_grace_time=30  # 延迟30秒内仍可执行
    )

    logger.info(f"🚀 监控服务启动中... 每 {interval_minutes} 分钟执行一次，Top N 进程: {TOP_N}")

    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("监控服务已正常停止")
    except Exception as e:
        logger.critical(f"调度器异常退出: {e}")


if __name__ == "__main__":
    main()