# Perf Watch

Perf Watch 是一个使用 Python 编写的系统性能监控与网络测试工具，专为 Linux 服务器环境 设计。它能够实时监控系统资源使用情况（CPU、内存、GPU、网络），并支持对目标主机进行 延迟测试（Ping） 和 路径追踪（Traceroute）

## Environment

```bash
uv venv
source .venv/bin/activate
uv lock
uv sync
```

## 系统信息工具（System Information Tool）

实时监控服务器关键资源使用情况，包括：

- **CPU 使用率**：显示整体及核心数
- **内存使用**：总内存、已用、使用率百分比
- **GPU 状态**（NVIDIA）：
  - 显存使用（已用 / 总量）
  - GPU 与显存使用率
  - 温度监控
-可选：显示占用显存最多的进程（--show-processes）
- **网络流量**：实时上传/下载速率（MB/s）
- **刷新频率**：每 2 秒自动更新

### Performance Watch Usage

```bash
sudo .venv/bin/python monitor_in_terminal.py
```

## 网络连接测试工具（Network Connectivity Tester）

使用 Python 编写的网络连通性测试工具，用于测试两台服务器或设备之间的 **延迟（Ping）** 和 **路径追踪（Traceroute）** 情况。适用于本地开发环境、内网服务器或云服务器之间的网络质量评估。

测试到目标ip服务器的网络请求，包括：

- **Ping 测试**：测量目标 IP 的延迟和丢包率
- **Traceroute 路径追踪**：显示数据包到达目标所经过的路由跳数
- **命令行参数支持**：可自定义测试次数、超时时间、最大跳数等
- **详细统计输出**：提供最小/最大/平均延迟、成功率等信息

### Network Usage

```bash
sudo .venv/bin/python network_client.py "Targrt IP"
```

## 发送信息到飞书群

获取飞书群机器人的WebHook，将获取的WebHook地址填入`.env`中，
填写INTERVAL_MINUTES决定监控间隔

### Robot Watch Usage

```bash
sudo .venv/bin/python monitor_sender.py
```

### Auto Send

使用apscheduler定期执行

### Deploy Usage

使用supervisor 管理进程，参数在scripts/params.sh中定义

```bash
bash scripts/deploy-conf.sh

sudo supervisorctl reread
sudo supervisorctl update

sudo supervisorctl start GPUMonitor
sudo supervisorctl status GPUMonitor
sudo supervisorctl stop GPUMonitor

sudo supervisorctl restart GPUMonitor

```

