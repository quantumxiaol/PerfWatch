#!/bin/bash

# 定义需要部署的服务列表（服务名称）
SERVICES=(
  "GPUMonitor"
)

# 服务参数定义（使用服务名称作为前缀）
# 示例：
# SERVICES_ITEM_SCRIPT_NAME="main.py"


GPUMonitor_SCRIPT_NAME="monitor_sender.py"
GPUMonitor_COMMAND_ARGS=""
GPUMonitor_PYTHON_EXECUTABLE="python3"
GPUMonitor_ENVIRONMENT_VAR=""