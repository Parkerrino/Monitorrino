import requests
import socket
import time
import psutil

SERVER_URL = "http://localhost:5050/heartbeat"
CLIENT_ID = socket.gethostname()  # Unique identifier for the client

def collect_stats():
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    net = psutil.net_io_counters()
    return {
        "cpu": cpu,
        "memory": {
            "percent": mem.percent,
            "used": mem.used,
            "total": mem.total
        },
        "disk": {
            "percent": disk.percent,
            "used": disk.used,
            "total": disk.total
        },

        
        "network": {
            "sent": net.bytes_sent,
            "recv": net.bytes_recv
        }
    }

while True:
    try:
        stats = collect_stats()
        payload = {
            "client_id": CLIENT_ID,
            "stats": stats
        }
        response = requests.post(SERVER_URL, json=payload)
        print(f"Heartbeat sent: {response.status_code}")
    except Exception as e:
        print(f"Failed to send heartbeat: {e}")
    time.sleep(10)