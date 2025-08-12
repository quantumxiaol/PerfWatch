from dotenv import load_dotenv
from typing import Optional
import os

# 加载 .env 文件（从项目根目录开始）
load_dotenv(".env")

class Config:
    def __init__(self):
        self.feishu_webhook_url = os.getenv("FEISHU_WEBHOOK_URL")
        self.feishu_robot_timeout = int(os.getenv("FEISHU_ROBOT_TIMEOUT"))
        self.feishu_robot_secret = os.getenv("FEISHU_ROBOT_SECRET")
        self.feishu_robot_timestamp = os.getenv("FEISHU_ROBOT_TIMESTAMP")
        self.interval_minutes = int(os.getenv("INTERVAL_MINUTES", 5))
        self.top_num_gpu_processes = int(os.getenv("TOP_NUM_GPU_PROCESSES", 5))
        self.terminal_time_flash = float(os.getenv("TERMINAL_TIME_FLASH", 1.0))
        
    @classmethod
    def validate(cls):
        pass
    
config = Config()
    