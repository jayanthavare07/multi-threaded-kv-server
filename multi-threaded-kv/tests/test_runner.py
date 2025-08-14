import socket
import time
import sys

HOST = "127.0.0.1"
PORT = 5000

def roundtrip(cmd: str) -> str:
    with socket.create_connection((HOST, PORT), timeout=3) as s:
        s.sendall((cmd.strip() + "\n").encode("utf-8"))
        return s.recv(4096).decode("utf-8").strip()

def run_basic_tests():
    ok = True
    resp = roundtrip("PUT a 1")
    ok &= (resp == "OK")
    resp = roundtrip("GET a")
    ok &= (resp == "OK 1")
    resp = roundtrip("UPDATE a 2")
    ok &= (resp == "OK")
    resp = roundtrip("GET a")
    ok &= (resp == "OK 2")
    resp = roundtrip("DELETE a")
    ok &= (resp == "OK")
    resp = roundtrip("GET a")
    ok &= (resp == "NOT_FOUND")

    print("BASIC TESTS:", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    passed = run_basic_tests()
    sys.exit(0 if passed else 1)
