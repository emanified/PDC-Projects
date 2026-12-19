"""
Chapter 6 Project, part 1: file server built on sockets
-------------------------------------------------------
TCP (port 9999): reliable, used to send files in 1024-byte chunks.
UDP (port 9998): connectionless, used for a quick "are you alive?" check.

Our own small protocol, one request per connection:
    client:  LIST\n            server:  OK <size>\n <file names>
    client:  GET <name>\n      server:  OK <size>\n <file bytes>
                               server:  ERROR <reason>\n

Run:  python server.py
"""
import socket
import threading
from pathlib import Path

HOST = "127.0.0.1"
TCP_PORT = 9999
UDP_PORT = 9998
CHUNK = 1024
DOCUMENTS = Path(__file__).parent / "documents"


def list_files():
    return sorted(p.name for p in DOCUMENTS.iterdir() if p.is_file())


def answer(conn, request):
    command, _, name = request.partition(" ")
    if command == "LIST":
        body = "\n".join(list_files()).encode()
        conn.sendall(f"OK {len(body)}\n".encode() + body)
    elif command == "GET" and name in list_files():   # only our own files
        path = DOCUMENTS / name
        conn.sendall(f"OK {path.stat().st_size}\n".encode())
        with path.open("rb") as f:
            while chunk := f.read(CHUNK):
                conn.sendall(chunk)
    else:
        conn.sendall(f"ERROR cannot do '{request}'\n".encode())


def handle_client(conn, address):
    """accept() gave this client its own socket; serve it in its own thread."""
    with conn:
        conn.settimeout(10)
        try:
            request = conn.makefile("r", encoding="utf-8").readline(300).strip()
            print(f"{address[0]}:{address[1]} asked: {request}", flush=True)
            answer(conn, request)
        except (OSError, UnicodeDecodeError) as error:
            print(f"{address[0]}:{address[1]} failed: {error}", flush=True)


def serve_status():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.bind((HOST, UDP_PORT))
        while True:
            try:
                _, address = udp.recvfrom(CHUNK)
                udp.sendto(f"alive, {len(list_files())} files".encode(), address)
            except ConnectionError:      # Windows: the last client went away
                continue


def main():
    threading.Thread(target=serve_status, daemon=True).start()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, TCP_PORT))
        server.listen(5)
        server.settimeout(0.5)           # wake up regularly so Ctrl+C works
        print(f"File server on {HOST}:{TCP_PORT} (TCP) and :{UDP_PORT} (UDP)",
              flush=True)
        while True:
            try:
                conn, address = server.accept()
            except socket.timeout:
                continue
            conn.setblocking(True)
            threading.Thread(target=handle_client, args=(conn, address),
                             daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Server stopped")
