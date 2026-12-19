"""
Chapter 6 Project, part 1: file client

Run:  python client.py status
      python client.py list
      python client.py get distributed.txt     (saved in downloads/)
"""
import socket
import sys
from pathlib import Path

HOST = "127.0.0.1"
TCP_PORT = 9999
UDP_PORT = 9998
CHUNK = 1024
DOWNLOADS = Path(__file__).parent / "downloads"


def request(line):
    """Send one request line over TCP and return the body of the reply."""
    with socket.create_connection((HOST, TCP_PORT), timeout=5) as sock:
        sock.sendall(f"{line}\n".encode())
        reply = sock.makefile("rb")
        status, _, detail = reply.readline().decode().strip().partition(" ")
        if status != "OK":
            raise RuntimeError(f"server said: {detail}")
        size, body = int(detail), b""
        # TCP is a stream: one recv may hold part of the file, so keep reading
        while len(body) < size:
            chunk = reply.read(min(CHUNK, size - len(body)))
            if not chunk:
                raise RuntimeError("connection closed too early")
            body += chunk
        return body


def list_files():
    return request("LIST").decode().splitlines()


def download(name):
    body = request(f"GET {name}")
    DOWNLOADS.mkdir(exist_ok=True)
    path = DOWNLOADS / Path(name).name
    path.write_bytes(body)
    return path


def status():
    """UDP has no connection and no guarantee, so a timeout is needed."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        udp.settimeout(2)
        udp.sendto(b"?", (HOST, UDP_PORT))
        return udp.recvfrom(CHUNK)[0].decode()


def main():
    command = sys.argv[1:]
    try:
        if command == ["status"]:
            print("Server is", status())
        elif command == ["list"]:
            print(*list_files(), sep="\n")
        elif len(command) == 2 and command[0] == "get":
            path = download(command[1])
            print(f"Saved {path} ({path.stat().st_size} bytes)")
        else:
            print(__doc__)
    except (OSError, RuntimeError) as error:
        sys.exit(f"Failed: {error}")


if __name__ == "__main__":
    main()
