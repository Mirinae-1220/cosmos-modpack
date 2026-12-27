"""Minecraft server list ping, to check from outside that an address reaches a running server.

    python mcping.py stellaris.kro.kr [port]

Prints the address the name resolves to (system resolver), the round trip, the version and the player count.
Exit code 0 when the server answered. Do not paste the printed address into Discord or docs (it is the server's IP).
"""
import json
import socket
import struct
import sys
import time


def varint(n):
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


def read_varint(sock):
    n = shift = 0
    while True:
        b = sock.recv(1)
        if not b:
            raise ConnectionError("connection closed")
        n |= (b[0] & 0x7F) << shift
        if not b[0] & 0x80:
            return n
        shift += 7


def recv_exact(sock, size):
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("connection closed")
        data += chunk
    return data


def ping(host, port=25565, timeout=10):
    addr = socket.gethostbyname(host)
    start = time.time()
    with socket.create_connection((addr, port), timeout=timeout) as s:
        hs = varint(0) + varint(767) + varint(len(host)) + host.encode() + struct.pack(">H", port) + varint(1)
        s.sendall(varint(len(hs)) + hs)
        s.sendall(varint(1) + varint(0))
        read_varint(s)
        read_varint(s)
        size = read_varint(s)
        status = json.loads(recv_exact(s, size))
        ms = int((time.time() - start) * 1000)
    return addr, ms, status


if __name__ == "__main__":
    host = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 25565
    try:
        addr, ms, status = ping(host, port)
    except Exception as e:
        print(f"{host}:{port} no answer: {e}")
        sys.exit(1)
    players = status.get("players", {})
    print(f"{host} -> {addr}:{port} {ms} ms, {status.get('version', {}).get('name')}, "
          f"players {players.get('online')}/{players.get('max')}")
