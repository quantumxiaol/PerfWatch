import os
from dotenv import load_dotenv
import requests
import json

from ..config import config
webhook_url=config.feishu_webhook_url
feishu_timeout=config.feishu_robot_timeout

def send_to_feishu_webhook(message):
    """
    使用飞书群机器人的Webhook发送消息。
    
    :param message: 想要发送的消息内容
    """
    
    headers = {
        'Content-Type': 'application/json'
    }
    data = {
        "msg_type": "text",
        "content": {
            "text": message
        }
    }
    
    try:
        response = requests.post(
            webhook_url, 
            headers=headers, 
            data=json.dumps(data),
            timeout=feishu_timeout
        )
        
        # ✅ 判断是否发送成功
        if response.status_code == 200:
            try:
                resp_json = response.json()
                # 飞书返回 {"StatusCode":0,"StatusMessage":"success"} 表示成功
                if resp_json.get("StatusCode") == 0:
                    return True
                else:
                    print(f"❌ 飞书返回错误: {resp_json.get('StatusMessage', 'Unknown')}")
                    return False
            except:
                print(f"❌ 响应不是合法 JSON: {response.text}")
                return False
        else:
            print(f"❌ HTTP 请求失败: {response.status_code}, {response.text}")
            return False

    except Exception as e:
        print(f"❌ 发送消息时发生异常: {e}")
        return False