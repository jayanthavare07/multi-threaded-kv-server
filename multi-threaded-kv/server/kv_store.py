import threading
from typing import Optional

class KeyValueStore:
    def __init__(self):
        self._lock = threading.RLock()
        self._data = {}

    def put(self, key: str, value: str) -> None:
        with self._lock:
            self._data[key] = value

    def get(self, key: str) -> Optional[str]:
        with self._lock:
            return self._data.get(key)

    def delete(self, key: str) -> bool:
        with self._lock:
            return self._data.pop(key, None) is not None

    def update(self, key: str, value: str) -> bool:
        with self._lock:
            if key in self._data:
                self._data[key] = value
                return True
            return False

    def size(self) -> int:
        with self._lock:
            return len(self._data)
