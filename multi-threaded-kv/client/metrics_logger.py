import csv
import time
from typing import Optional

class MetricsLogger:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self._header_written = False

    def log(self, ts: float, op: str, latency_ms: float, ok: bool, error: Optional[str] = None):
        write_header = False
        if not self._header_written:
            write_header = True
            self._header_written = True
        with open(self.csv_path, "a", newline="") as f:
            w = csv.writer(f)
            if write_header:
                w.writerow(["timestamp", "op", "latency_ms", "ok", "error"])
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)),
                        op, f"{latency_ms:.3f}", int(ok), error or ""])
