import asyncio
import os
import socket
import time
import threading
from threading import Thread
from multiprocessing import Value

import psutil
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

# Dependency list to check
DEPENDENCIES = ["pandas", "numpy", "psutil", "uvicorn", "fastapi", "requests"]

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Shared flag to control CPU burner running state
cpu_burner_running = Value('b', False)

# Threading event to signal stop
stop_burn = threading.Event()

# Store dependency check results on startup
dependency_status = {}

# Record app start time for uptime calculation
app_start_time = time.time()


def check_dependencies():
    """
    Verify Python package availability by importing them.
    Populate dependency_status dict with True (installed) or False (missing).
    """
    import importlib
    status = {}
    for dep in DEPENDENCIES:
        try:
            importlib.import_module(dep)
            status[dep] = True
        except ImportError:
            status[dep] = False
    return status


def cpu_burn(duration_sec: int = 60, target_cpu_pct: float = 10.0):
    """
    Background process to consume roughly target_cpu_pct CPU for duration_sec seconds.
    Uses busy wait and sleep cycles to throttle CPU usage.
    Stops early if stop_burn event is set.
    """
    global cpu_burner_running
    cpu_burner_running.value = True
    start_time = time.time()
    interval = 0.1  # seconds
    busy_time = interval * target_cpu_pct / 100
    idle_time = interval - busy_time

    while (time.time() - start_time < duration_sec) and (not stop_burn.is_set()):
        interval_start = time.time()
        # Busy loop for busy_time seconds
        while (time.time() - interval_start < busy_time) and (not stop_burn.is_set()):
            # Do some math operation to simulate work
            _ = sum(i * i for i in range(100))
        # Sleep for idle_time seconds
        if stop_burn.is_set():
            break
        time.sleep(idle_time)

    cpu_burner_running.value = False


@app.on_event("startup")
async def startup_event():
    global dependency_status
    # Check dependencies once at startup
    dependency_status = check_dependencies()

    # Launch CPU burner in background thread to avoid blocking
    burner_thread = Thread(target=cpu_burn, args=(60, 10), daemon=True)
    burner_thread.start()


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """
    Render main dashboard page with dependency status.
    Real-time stats updated by JS polling /api/stats.
    """
    hostname = socket.gethostname()
    uptime_seconds = int(time.time() - app_start_time)

    # Render with dependency status and hostname, uptime
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "dependency_status": dependency_status,
            "hostname": hostname,
            "uptime_seconds": uptime_seconds,
        },
    )


@app.get("/api/stats")
async def api_stats():
    """
    JSON endpoint returning live CPU %, memory used, and total memory.
    Updated every 5 seconds via frontend JS.
    """
    cpu_percent = psutil.cpu_percent(interval=None)  # non-blocking
    mem = psutil.virtual_memory()
    mem_used_mb = mem.used / (1024 * 1024)
    mem_total_mb = mem.total / (1024 * 1024)
    uptime_seconds = int(time.time() - app_start_time)
    hostname = socket.gethostname()

    return JSONResponse(
        {
            "cpu_percent": round(cpu_percent, 2),
            "mem_used_mb": round(mem_used_mb, 2),
            "mem_total_mb": round(mem_total_mb, 2),
            "uptime_seconds": uptime_seconds,
            "hostname": hostname,
        }
    )


@app.post("/stop-cpu-burn")
async def stop_cpu_burn():
    """
    API endpoint to stop the CPU burner before timeout.
    """
    stop_burn.set()
    return {"message": "CPU burn stopped"}

