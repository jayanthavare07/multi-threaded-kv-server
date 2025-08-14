import socket
import argparse
import sys

def send_command(host: str, port: int, cmd: str):
    if not cmd.endswith("\n"):
        cmd += "\n"
    with socket.create_connection((host, port), timeout=5) as s:
        s.sendall(cmd.encode("utf-8"))
        data = s.recv(4096)
        sys.stdout.write(data.decode("utf-8"))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="KV client")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("cmd", help="e.g., 'PUT foo bar' or 'GET foo'")
    args = parser.parse_args()
    send_command(args.host, args.port, args.cmd)
