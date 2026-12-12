import multiprocessing as mp
import os
import time
import psutil


def _worker():
    time.sleep(0.8)


def process_demo():
    ctx = mp.get_context("spawn")

    child = ctx.Process(
        target=_worker,
        name="SmartOSWorker"
    )

    child.start()

    pid = child.pid
    alive = child.is_alive()

    try:
        child.join(timeout=8)

        if child.is_alive():
            child.terminate()
            child.join(timeout=3)

            raise RuntimeError(
                "Demo worker exceeded its time limit."
            )

        exit_code = child.exitcode

        return {
            "parent_pid": os.getpid(),
            "child_pid": pid,
            "alive_after_start": alive,
            "alive_after_join": child.is_alive(),
            "exit_code": exit_code,
            "events": [
                f"Child process created (PID {pid})",
                f"Child alive after start: {alive}",
                "Parent joined child process",
                f"Child exit code: {exit_code}"
            ]
        }

    finally:
        if child.is_alive():
            child.terminate()
            child.join(timeout=3)

        if not child.is_alive():
            child.close()


def list_processes():
    rows = []

    for process in psutil.process_iter([
        "pid",
        "name",
        "status",
        "memory_percent"
    ]):
        try:
            info = process.info

            rows.append({
                "pid": info["pid"],
                "name": info["name"] or "Unknown",
                "status": info["status"] or "Unknown",
                "memory": round(
                    info["memory_percent"] or 0, 2
                )
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    return sorted(
        rows,
        key=lambda process: process["memory"],
        reverse=True
    )[:20]
