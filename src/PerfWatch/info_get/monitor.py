import psutil
import time
from .utils import bytes_to_mb, bytes_to_gb
from .gpu import get_gpu_info

def get_cpu_info():
    cpu_percent = psutil.cpu_percent(interval=1)
    cpu_count = psutil.cpu_count(logical=True)
    return {
        'percent': cpu_percent,
        'count': cpu_count
    }

def get_memory_info():
    mem = psutil.virtual_memory()
    return {
        'used': bytes_to_gb(mem.used),
        'total': bytes_to_gb(mem.total),
        'percent': mem.percent
    }

def get_network_io():
    net1 = psutil.net_io_counters()
    time.sleep(1)
    net2 = psutil.net_io_counters()

    upload_speed = net2.bytes_sent - net1.bytes_sent
    download_speed = net2.bytes_recv - net1.bytes_recv

    return {
        'upload_mb': bytes_to_mb(upload_speed),
        'download_mb': bytes_to_mb(download_speed)
    }

def collect_system_info():
    return {
        'cpu': get_cpu_info(),
        'memory': get_memory_info(),
        'network': get_network_io(),
        'gpu': get_gpu_info()
    }