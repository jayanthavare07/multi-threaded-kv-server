from typing import Tuple, Optional

def parse_request(line: str) -> Tuple[str, list]:
    parts = line.strip().split(" ", 2)
    if not parts or not parts[0]:
        return "ERROR", ["Empty command"]
    cmd = parts[0].upper()
    if cmd in ("GET", "DELETE"):
        if len(parts) < 2:
            return "ERROR", [f"{cmd} requires <key>"]
        return cmd, [parts[1]]
    elif cmd in ("PUT", "UPDATE"):
        if len(parts) < 3:
            return "ERROR", [f"{cmd} requires <key> <value>"]
        key = parts[1]
        value = parts[2]
        return cmd, [key, value]
    elif cmd == "PING":
        return "PING", []
    else:
        return "ERROR", [f"Unknown command: {cmd}"]

def format_response(status: str, payload: Optional[str] = None) -> bytes:
    if payload is None:
        return (status + "\n").encode("utf-8")
    return (f"{status} {payload}\n").encode("utf-8")
