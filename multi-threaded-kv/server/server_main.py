import socket
import threading
import signal
import argparse
from typing import Tuple
from .kv_store import KeyValueStore
from .protocol import parse_request, format_response
from .thread_pool import ThreadPool
from .utils import setup_logger

logger = setup_logger()

def handle_client(conn: socket.socket, addr: Tuple[str, int], store: KeyValueStore):
    conn.settimeout(300)  
    with conn:
        buffer = b""
        while True:
            try:
                data = conn.recv(4096)
            except socket.timeout:
                logger.info(f"Client {addr} timeout, closing.")
                break
            if not data:
                break
            buffer += data
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                line_str = line.decode("utf-8", errors="replace")
                cmd, args = parse_request(line_str)

                if cmd == "ERROR":
                    resp = format_response("ERROR", args[0])
                elif cmd == "PING":
                    resp = format_response("OK", "PONG")
                elif cmd == "GET":
                    val = store.get(args[0])
                    if val is None:
                        resp = format_response("NOT_FOUND")
                    else:
                        resp = format_response("OK", val)
                elif cmd == "PUT":
                    store.put(args[0], args[1])
                    resp = format_response("OK")
                elif cmd == "UPDATE":
                    ok = store.update(args[0], args[1])
                    resp = format_response("OK" if ok else "NOT_FOUND")
                elif cmd == "DELETE":
                    ok = store.delete(args[0])
                    resp = format_response("OK" if ok else "NOT_FOUND")
                else:
                    resp = format_response("ERROR", "Unhandled command")

                try:
                    conn.sendall(resp)
                except BrokenPipeError:
                    return
    logger.debug(f"Client {addr} disconnected.")

def serve(host: str, port: int, workers: int, backlog: int):
    store = KeyValueStore()
    pool = ThreadPool(num_workers=workers)
    stop_event = threading.Event()

    def shutdown(signum=None, frame=None):
        logger.info("Shutting down server...")
        stop_event.set()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen(backlog)
        logger.info(f"Server listening on {host}:{port} with {workers} workers (backlog={backlog})")

        while not stop_event.is_set():
            try:
                conn, addr = s.accept()
            except OSError:
                break
            pool.submit(handle_client, conn, addr, store)

    pool.shutdown()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Multi-threaded KV server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--backlog", type=int, default=128)
    args = parser.parse_args()
    serve(args.host, args.port, args.workers, args.backlog)
