"""
GPU 信息收集模块

此模块包含以下功能：
- 初始化 NVIDIA Management Library (NVML)
- 获取系统中所有 GPU 的基本信息
- 获取占用显存最多的前 n 个进程信息

字段解释:
- id: GPU 的索引号
- name: GPU 名称
- memory_used: 当前使用的显存量 (GB)
- memory_total: 总显存量 (GB)
- gpu_util: GPU 使用率 (%)
- mem_util: 显存使用率 (%)
- temperature: GPU 温度 (摄氏度)
- pid: 进程 ID
- name: 进程名称
- memory_mb: 进程占用的显存量 (MB)
- gpu_id: 进程运行所在的 GPU 索引
"""

import pynvml
import os
import logging
logger = logging.getLogger(__name__)
def init_gpu():
    """
    安全初始化 NVML，避免重复初始化。
    :return: 成功返回 True，失败返回 False
    """
    try:
        pynvml.nvmlInit()
        logger.info("[GPU] NVML 初始化成功")
        return True
    except pynvml.NVMLError as e:
        error_msg = str(e.value).lower()
        if "already initialized" in error_msg:
            logger.debug("[GPU] NVML 已初始化，跳过")  # 使用 debug 级别更合适
            return True  # 已初始化也算成功
        elif "driver not loaded" in error_msg:
            logger.error("[GPU] 驱动未加载或 NVIDIA 驱动未安装")
        elif "no permission" in error_msg:
            logger.error("[GPU] 权限不足（建议检查用户是否在 video 组）")
        elif "library not found" in error_msg:
            logger.error("[GPU] NVML 库未找到")
        else:
            logger.error(f"[GPU] NVML 错误: {e.value}")
        return False
    except Exception as e:
        logger.exception(f"[GPU] 未知错误: {type(e).__name__}: {e}")
        return False
def get_gpu_info():
    """
    获取系统中所有 GPU 的信息。

    :return: 包含每个 GPU 的信息字典列表。如果发生错误，则返回包含错误信息的字典。
    """
    info = []
    try:
        device_count = pynvml.nvmlDeviceGetCount()
        for i in range(device_count):
            try:
                handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                raw_name = pynvml.nvmlDeviceGetName(handle)
                name = raw_name.decode('utf-8') if isinstance(raw_name, bytes) else raw_name
                mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
                temperature = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)

                info.append({
                    'id': i,
                    'name': name,
                    'memory_used': mem_info.used / 1024**3,
                    'memory_total': mem_info.total / 1024**3,
                    'gpu_util': utilization.gpu,
                    'mem_util': utilization.memory,
                    'temperature': temperature
                })
            except Exception as e:
                info.append({
                    'id': i,
                    'error': f"GPU-{i} 获取失败: {str(e)}"
                })
    except Exception as e:
        info.append({
            'id': -1,
            'error': f"NVML 初始化失败: {str(e)}"
        })
    return info



def get_top_gpu_processes(n=5):
    """
    获取当前所有 GPU 上显存占用最高的前 n 个进程，并提取其项目路径信息。

    :param n: 返回显存占用最高的前 n 个进程，默认为 5。
    :type n: int

    :return: 按显存使用量降序排列的进程列表，每个进程是一个字典，包含以下字段：
                - 'pid': int, 进程 ID
                - 'name': str, 进程名（如 python、python3.11）
                - 'memory_mb': float, 该进程占用的 GPU 显存（单位：MB）
                - 'gpu_id': int, 所在 GPU 的索引（从 0 开始）
                - 'script_path': str, 启动该进程的主脚本或可执行文件的完整路径
                                （例如：/mnt/data/shared/whisper/main.py）
                - 'project_root': str, 推断的项目根目录（即脚本所在目录）
                                （例如：/mnt/data/shared/whisper）
                如果获取失败或无进程，返回空列表 []。
    :rtype: list[dict]
    """
    processes = []
    try:
        device_count = pynvml.nvmlDeviceGetCount()
        for gpu_id in range(device_count):
            handle = pynvml.nvmlDeviceGetHandleByIndex(gpu_id)
            try:
                compute_procs = pynvml.nvmlDeviceGetComputeRunningProcesses(handle)
            except pynvml.NVMLError_NotSupported:
                compute_procs = []
            except Exception:
                continue

            for proc in compute_procs:
                pid = proc.pid
                try:
                    mem_mb = proc.usedGpuMemory / (1024 ** 2)
                except:
                    mem_mb = 0

                try:
                    with open(f"/proc/{pid}/comm", "r") as f:
                        name = f.read().strip()
                except Exception:
                    name = "unknown"

                script_path = "unknown"
                project_root = "unknown"
                try:
                    with open(f"/proc/{pid}/cmdline", "rb") as f:
                        cmdline = f.read().decode('utf-8', errors='replace').strip('\x00')
                        if cmdline:
                            # 取第一个非空参数（通常是脚本路径）
                            args = [arg for arg in cmdline.split('\x00') if arg.strip()]
                            if len(args) > 0:
                                script_path = args[0]
                                # 推断项目根目录：脚本所在目录
                                project_root = os.path.dirname(script_path)
                                # 或者更进一步：虚拟环境名或上级目录
                                # project_root = os.path.dirname(os.path.dirname(script_path))  # 上一级
                except Exception:
                    script_path = "unknown"
                    project_root = "unknown"

                processes.append({
                    'pid': pid,
                    'name': name,
                    'memory_mb': round(mem_mb, 1),
                    'gpu_id': gpu_id,
                    'script_path': script_path,        # 启动脚本路径
                    'project_root': project_root,      # 项目根目录
                })

    except Exception as e:
        print(f"[Error] 无法获取 GPU 进程信息: {e}")
        return []

    processes.sort(key=lambda x: x['memory_mb'], reverse=True)
    return processes[:n]