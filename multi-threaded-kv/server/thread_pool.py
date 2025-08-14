import threading
import queue
from typing import Callable, Any

class ThreadPool:
    def __init__(self, num_workers: int, max_queue_size: int = 0):
        self._tasks = queue.Queue(maxsize=max_queue_size)
        self._workers = []
        self._stop = threading.Event()

        for _ in range(num_workers):
            t = threading.Thread(target=self._worker, daemon=True)
            t.start()
            self._workers.append(t)

    def submit(self, fn: Callable, *args, **kwargs):
        self._tasks.put((fn, args, kwargs))

    def _worker(self):
        while not self._stop.is_set():
            try:
                fn, args, kwargs = self._tasks.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                fn(*args, **kwargs)
            finally:
                self._tasks.task_done()

    def shutdown(self, wait: bool = True):
        self._stop.set()
        if wait:
            for t in self._workers:
                t.join(timeout=1.0)
