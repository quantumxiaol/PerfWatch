#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sudo .venv/bin/python network_client.py ""

"""


import argparse
from ping3 import ping, verbose_ping
from scapy.all import traceroute


def main():
    # 创建参数解析器
    parser = argparse.ArgumentParser(description="测试两台服务器之间的网络连接情况")
    parser.add_argument('target_ip', help="目标服务器的IP地址")
    parser.add_argument('--count', type=int, default=4, help="ping 测试次数 (默认: 4)")
    parser.add_argument('--timeout', type=float, default=2, help="ping 超时时间（秒）(默认: 2)")
    parser.add_argument('--maxttl', type=int, default=20, help="traceroute 最大跳数 (默认: 20)")

    # 解析命令行参数
    args = parser.parse_args()

    target_ip = args.target_ip

    print(f"正在测试与目标服务器 {target_ip} 的网络连接...\n")

    # 1. 使用 ping 测试延迟和丢包
    print("=== Ping 测试 ===")
    delays = []
    for _ in range(args.count):
        delay = ping(target_ip, timeout=args.timeout)
        if delay is not None:
            delays.append(delay * 1000)  # 转换为毫秒
            print(f"来自 {target_ip} 的回复: 时间={delay * 1000:.2f}ms")
        else:
            print(f"请求超时。")

    if delays:
        avg_delay = sum(delays) / len(delays)
        min_delay = min(delays)
        max_delay = max(delays)
        print(f"\nPing 统计信息:")
        print(f"  最小延迟 = {min_delay:.2f}ms, 最大延迟 = {max_delay:.2f}ms, 平均延迟 = {avg_delay:.2f}ms")
        print(f"  成功 {len(delays)}/{args.count} 次，丢包率 = {(args.count - len(delays)) / args.count * 100:.1f}%")
    else:
        print("所有 ping 请求均超时。")

    # 2. 使用 traceroute 测试路径
    print(f"\n=== Traceroute 路径追踪 (最大跳数: {args.maxttl}) ===")
    try:
        result, unans = traceroute(target_ip, maxttl=args.maxttl, verbose=False)
        if result:
            print("\n路径信息:")
            result.show()
        else:
            print("未收到任何响应。")
    except Exception as e:
        print(f"Traceroute 失败: {e}")


if __name__ == "__main__":
    main()