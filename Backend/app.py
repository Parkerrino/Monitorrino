import socket
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
import psutil

app = Flask(__name__)
CORS(app)

clients = set()

# Store latest stats per client_id
client_stats = {}
lock = threading.Lock()

def handle_client(conn, addr):
    clients.add(addr)
    print(f"Client {addr} connected.")
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break
            print(f"Heartbeat from {addr}: {data.decode().strip()}")
    except Exception as e:
        print(f"Error with {addr}: {e}")
    finally:
        clients.remove(addr)
        conn.close()
        print(f"Client {addr} disconnected.")

@app.route('/heartbeat', methods=['POST'])
def heartbeat():
    data = request.get_json()
    client_id = data.get("client_id", "unknown")
    stats = data.get("stats", {})
    with lock:
        client_stats[client_id] = stats
    print(f"Heartbeat received from {client_id}")
    return jsonify({"status": "ok"})

@app.route('/stats')
def stats():
    # Return all client stats
    with lock:
        return jsonify(client_stats)
    

def alerting_system():
    if psutil.cpu_percent() > 80:
        print("ALERT: High CPU usage detected!")
    if psutil.virtual_memory().percent > 80:
        print("ALERT: High Memory usage detected!")
    if psutil.disk_usage('/').percent > 90:
        print("ALERT: High Disk usage detected!")
    threading.Timer(60, alerting_system).start()


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('0.0.0.0', 5000))
    server.listen()
    print("Monitoring server started on port 5000.")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)

