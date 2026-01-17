# server.py
import socket, os, time, csv
from pathlib import Path

HOST = '0.0.0.0'
PORT = 9000
OUT_DIR = Path("received")
OUT_DIR.mkdir(exist_ok=True)

logfile = OUT_DIR / "recv_log.csv"
if not logfile.exists():
    with open(logfile, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['filename','filesize','recv_time','recv_timestamp','client'])

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen(5)
print("Server listening on", HOST, PORT)

while True:
    conn, addr = s.accept()
    client = f"{addr[0]}:{addr[1]}"
    try:
        # Receive filename
        fname_data = conn.recv(256).decode().strip()
        if not fname_data:
            continue
        conn.sendall(b'OKFN')
        
        # Receive file size
        size_data = conn.recv(64).decode().strip()
        if not size_data:
            continue
        size = int(size_data)
        conn.sendall(b'OKSZ')
        
        # Receive file data
        received = b''
        while len(received) < size:
            chunk = conn.recv(4096)
            if not chunk: 
                break
            received += chunk
            
        ts = time.time()
        outpath = OUT_DIR / fname_data
        with open(outpath, 'wb') as f: 
            f.write(received)
        with open(logfile, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([fname_data, len(received), time.ctime(ts), ts, client])
        print(f"Received {fname_data} ({len(received)} bytes) from {client}")
        
    except Exception as e:
        print(f"Error handling client {client}: {e}")
    finally:
        conn.close()
