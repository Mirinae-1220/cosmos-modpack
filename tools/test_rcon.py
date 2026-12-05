import importlib.util
import socket
import struct
import threading
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("cosmos_rcon", Path(__file__).with_name("rcon.py"))
rcon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rcon)


def packet(request_id, kind, body=b""):
    data = struct.pack("<ii", request_id, kind) + body + b"\0\0"
    return struct.pack("<i", len(data)) + data


class Connection:
    def __init__(self, chunks):
        self.chunks = iter(chunks)

    def recv(self, size):
        return next(self.chunks, b"")


class RconTests(unittest.TestCase):
    def test_fragmented_packet(self):
        data = packet(7, 0, "정상".encode())
        self.assertEqual(rcon.receive(Connection([bytes([b]) for b in data])), (7, 0, "정상"))

    def test_truncated_packet(self):
        data = packet(7, 0, b"saved")
        with self.assertRaises(ConnectionError):
            rcon.receive(Connection([data[:4], data[4:8]]))

    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            rcon.receive(Connection([struct.pack("<i", 9)]))

    def test_invalid_terminator(self):
        data = packet(7, 0, b"saved")
        with self.assertRaises(ValueError):
            rcon.receive(Connection([data[:4], data[4:-2] + b"xx"]))

    def serve(self, handler):
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(5)
        port = listener.getsockname()[1]
        errors = []

        def work():
            try:
                with listener, listener.accept()[0] as client:
                    client.settimeout(5)
                    handler(client)
            except Exception as error:
                errors.append(error)

        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        return port, thread, errors

    def test_authenticated_commands(self):
        def handler(client):
            self.assertEqual(rcon.receive(client), (1, 3, "fake-password"))
            client.sendall(packet(1, 0) + packet(1, 2))
            self.assertEqual(rcon.receive(client), (2, 2, "list"))
            client.sendall(packet(2, 0, b"players 0"))
            self.assertEqual(rcon.receive(client), (3, 2, "save-on"))
            client.sendall(packet(3, 0, b"enabled"))

        port, thread, errors = self.serve(handler)
        self.assertEqual(rcon.run("fake-password", ["list", "save-on"], port), ["players 0", "enabled"])
        thread.join(5)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])

    def test_authentication_failure(self):
        def handler(client):
            rcon.receive(client)
            client.sendall(packet(-1, 2))

        port, thread, errors = self.serve(handler)
        with self.assertRaises(PermissionError):
            rcon.run("fake-password", ["list"], port)
        thread.join(5)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
