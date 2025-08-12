import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
import requests
import json
from PerfWatch.feishu.feishu_robot import send_to_feishu_webhook


# 示例：发送一条测试消息
if __name__ == "__main__":
    send_to_feishu_webhook("这是从Perf Watch发来的测试消息2")