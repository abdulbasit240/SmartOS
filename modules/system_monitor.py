import psutil
import platform
import os
from datetime import datetime


def get_system_stats():
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(
        os.path.abspath(os.sep)
    )

    return {
        "system": platform.system(),
        "processor": platform.processor(),
        "hostname": platform.node(),
        "cpu_usage": psutil.cpu_percent(interval=0.1),
        "cpu_cores": psutil.cpu_count(logical=True),
        "ram_usage": memory.percent,
        "ram_total": round(memory.total / 1024**3, 2),
        "ram_used": round(memory.used / 1024**3, 2),
        "disk_usage": disk.percent,
        "disk_total": round(disk.total / 1024**3, 2),
        "disk_used": round(disk.used / 1024**3, 2),
        "processes": len(psutil.pids()),
        "boot_time": datetime.fromtimestamp(
            psutil.boot_time()
        ).strftime("%d %b %Y, %H:%M"),
        "updated": datetime.now().strftime("%H:%M:%S")
    }
