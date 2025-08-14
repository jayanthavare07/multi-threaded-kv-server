import json
import random
import socket
import threading
import time
import argparse
from typing import Dict, Tuple
from .metrics_logger import MetricsLogger

def pick_op(mix: Dict[str, float]) -> str:
    r = random.random()
    cum = 0.0
    for op, w in mix.items():
        cum += w
        if r <= cum:
            return op
    return list(mix.keys())[-1]

def make_key(prefix: str, count: int) -> str:
    return f"{prefix}{random.randint(0, count-1)}"

def make_value(n: int) -> str:
    return "".join(random.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))

def run_thread(cfg: dict, stop_time: float, metrics: MetricsLogger, thread_id: int):
    host, port = cfg["host"], cfg["port"]
    reuse = cfg.get("connection_reuse", True)
    rate = cfg.get("rate_limit_per_thread", 0)

    s = None
    if reuse:
        s = socket.create_connection((host, port), timeout=5)

    try:
        while time.time() < stop_time:
            op = pick_op(cfg["mix"])
            key = make_key(cfg["keyspace"]["prefix"], cfg["keyspace"]["count"])

            if op == "GET":
                cmd = f"GET {key}\n"
            elif op == "PUT":
                cmd = f"PUT {key} {make_value(cfg['value_bytes'])}\n"
            elif op == "UPDATE":
                cmd = f"UPDATE {key} {make_value(cfg['value_bytes'])}\n"
            elif op == "DELETE":
                cmd = f"DELETE {key}\n"
            else:
                continue

            start = time.perf_counter()
            try:
                if not reuse:
                    s = socket.create_connection((host, port), timeout=5)
                s.sendall(cmd.encode("utf-8"))
                resp = recv_line(s)
                ok = resp.startswith("OK") or resp.startswith("OK ")
                err = None if ok else resp.strip()
                latency_ms = (time.perf_counter() - start) * 1000.0
                metrics.log(time.time(), op, latency_ms, ok, err)
            except Exception as e:
                latency_ms = (time.perf_counter() - start) * 1000.0
                metrics.log(time.time(), op, latency_ms, False, str(e))
                try:
                    if s:
                        s.close()
                except:
                    pass
                time.sleep(0.05)
                s = socket.create_connection((host, port), timeout=5)

            if not reuse:
                s.close()
                s = None

            if rate > 0:
                time.sleep(max(0.0, 1.0 / rate))
    finally:
        if s:
            try:
                s.close()
            except:
                pass

def recv_line(sock: socket.socket) -> str:
    buf = b""
    while True:
        chunk = sock.recv(4096)
        if not chunk:
            break
        buf += chunk
        if b"\n" in buf:
            line, _ = buf.split(b"\n", 1)
            return line.decode("utf-8", errors="replace")
    return ""

def main(config_path: str):
    with open(config_path, "r") as f:
        cfg = json.load(f)

    metrics = MetricsLogger(cfg.get("metrics_csv", "results.csv"))
    threads = []
    duration = cfg.get("duration_seconds", 30)
    stop_time = time.time() + duration

    for i in range(cfg.get("threads", 8)):
        t = threading.Thread(target=run_thread, args=(cfg, stop_time, metrics, i), daemon=True)
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="KV Load Generator")
    parser.add_argument("--config", default="client/workload_config.json")
    args = parser.parse_args()
    main(args.config)
