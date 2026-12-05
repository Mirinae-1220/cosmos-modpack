import os
import socket
import struct
import sys


def receive_exact(connection, size):
    result = bytearray()
    while len(result) < size:
        chunk = connection.recv(size - len(result))
        if not chunk:
            raise ConnectionError("RCON connection closed before the response was complete")
        result.extend(chunk)
    return bytes(result)


def receive(connection):
    size = struct.unpack("<i", receive_exact(connection, 4))[0]
    if not 10 <= size <= 4 * 1024 * 1024:
        raise ValueError("Invalid RCON response size")
    packet = receive_exact(connection, size)
    if packet[-2:] != b"\0\0":
        raise ValueError("Invalid RCON response terminator")
    request_id, kind = struct.unpack("<ii", packet[:8])
    return request_id, kind, packet[8:-2].decode("utf-8", "replace")


def send(connection, request_id, kind, text):
    packet = struct.pack("<ii", request_id, kind) + text.encode("utf-8") + b"\0\0"
    connection.sendall(struct.pack("<i", len(packet)) + packet)


def run(password, commands, port=25598):
    with socket.create_connection(("127.0.0.1", port), timeout=30) as connection:
        send(connection, 1, 3, password)
        while True:
            request_id, kind, _ = receive(connection)
            if request_id == -1:
                raise PermissionError("RCON authentication failed")
            if kind == 2:
                if request_id != 1:
                    raise ValueError("Unexpected RCON authentication response")
                break
        results = []
        for request_id, command in enumerate(commands, 2):
            send(connection, request_id, 2, command)
            response_id, _, response = receive(connection)
            if response_id != request_id:
                raise ValueError("Unexpected RCON command response")
            results.append(response)
        return results


def main():
    password = os.environ.get("RCON_PASSWORD")
    args = sys.argv[1:]
    if password is None:
        if len(args) < 2:
            raise ValueError("Usage: rcon.py <password> <command> [command ...]")
        password, args = args[0], args[1:]
    if not args:
        raise ValueError("No RCON command supplied")
    for command, response in zip(args, run(password, args, int(os.environ.get("RCON_PORT", "25598")))):
        print(command, "->", response)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
