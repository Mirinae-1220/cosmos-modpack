import hashlib
import json
import socket
import struct
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

import rcon

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'server' / 'snapshot.ps1'


def quote(value):
    return "'" + str(value).replace("'", "''") + "'"


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='cosmos-snapshot-test-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.server = self.root / 'server'
        self.destination = self.root / 'backup'
        self.server.mkdir()
        self.destination.mkdir()
        (self.server / 'world').mkdir()
        (self.server / 'world' / 'fake.txt').write_text('fake world', encoding='utf-8')
        self.commands = []
        self.closed = threading.Event()
        self.connections = []

    def configure(self, online=False, already_disabled=False, chunky_running=True):
        game = socket.socket()
        game.bind(('127.0.0.1', 0))
        game_port = game.getsockname()[1]
        if online:
            game.listen()
            self.addCleanup(game.close)
        else:
            game.close()
        listener = socket.socket()
        listener.bind(('127.0.0.1', 0))
        listener.listen()
        listener.settimeout(0.2)
        self.addCleanup(listener.close)
        rcon_port = listener.getsockname()[1]
        (self.server / 'server.properties').write_text(f'server-port={game_port}\nrcon.port={rcon_port}\nrcon.password=fake-password\n')

        def serve():
            while not self.closed.is_set():
                try:
                    client, _ = listener.accept()
                except socket.timeout:
                    continue
                except OSError:
                    return
                with client:
                    client.settimeout(5)
                    request_id, _, _ = rcon.receive(client)
                    rcon.send(client, request_id, 2, '')
                    request_id, _, command = rcon.receive(client)
                    self.commands.append(command)
                    responses = {'save-off': 'Saving is already turned off' if already_disabled else 'Automatic saving is now disabled', 'save-all flush': 'Saved the game', 'save-on': 'Automatic saving is now enabled',
                                 'chunky pause': '[Chunky] Task paused for minecraft:overworld.' if chunky_running else '[Chunky] No tasks running.',
                                 'chunky continue': '[Chunky] Task continuing for minecraft:overworld.'}
                    rcon.send(client, request_id, 0, responses.get(command, 'Unknown command'))

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        self.addCleanup(lambda: (self.closed.set(), thread.join(2)))

    def invoke(self, fail_archive=False):
        prefix = "function tar { $global:LASTEXITCODE=1 }; " if fail_archive else ''
        command = prefix + f'& {quote(SCRIPT)} -Server {quote(self.server)} -Dest @({quote(self.destination)}) -Stage {quote(self.root)} -RetryDelay 0'
        return subprocess.run(['powershell.exe', '-NoProfile', '-Command', command], capture_output=True, timeout=30)

    def test_offline_archive_and_hash(self):
        self.configure()
        excluded = self.server / 'simplebackups'
        excluded.mkdir()
        (excluded / 'old.zip').write_bytes(b'fake old backup')
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        archive, = self.destination.glob('*.tar')
        self.assertEqual(archive.with_suffix('.tar.sha256').read_text().split()[0].lower(), hashlib.sha256(archive.read_bytes()).hexdigest())
        import tarfile
        with tarfile.open(archive) as tar:
            self.assertIn('./world/fake.txt', tar.getnames())
            self.assertFalse(any('old.zip' in name for name in tar.getnames()))
        self.assertEqual(self.commands, [])

    def test_retention_only_after_success(self):
        self.configure()
        for index in range(4):
            archive = self.destination / f'cosmos-server-20000101-00000{index}.tar'
            archive.write_bytes(b'fake old backup')
            Path(str(archive) + '.sha256').write_text('fake checksum')
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(len(list(self.destination.glob('*.tar'))), 3)
        self.assertEqual(len(list(self.destination.glob('*.sha256'))), 3)

    def test_archive_failure_restores_saving_and_preserves_backup(self):
        self.configure(online=True)
        old = self.destination / 'cosmos-server-20000101-000000.tar'
        old.write_bytes(b'fake old backup')
        result = self.invoke(fail_archive=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.commands, ['chunky pause', 'save-off', 'save-all flush', 'save-on', 'chunky continue'])
        self.assertEqual(old.read_bytes(), b'fake old backup')
        self.assertEqual(list(self.root.glob('*.tar')), [])

    def test_stale_save_off_is_recovered(self):
        # an earlier run killed between save-off and save-on must not leave world saving off for good
        self.configure(online=True, already_disabled=True)
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(self.commands, ['chunky pause', 'save-off', 'save-all flush', 'save-on', 'chunky continue'])
        self.assertEqual(len(list(self.destination.glob('*.tar'))), 1)
        self.assertIn(b'WARNING', result.stdout)

    def test_online_archive_restores_saving(self):
        self.configure(online=True)
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(self.commands, ['chunky pause', 'save-off', 'save-all flush', 'save-on', 'chunky continue'])
        self.assertEqual(len(list(self.destination.glob('*.tar'))), 1)

    def test_marker_removed_after_success(self):
        self.configure(online=True)
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertFalse((self.server / '.save-off-marker').exists())

    def test_killed_run_with_paused_chunky_is_resumed(self):
        # an earlier run was killed after pausing Chunky: its marker says chunky=1, so this run must continue Chunky
        self.configure(online=True, already_disabled=True, chunky_running=False)
        (self.server / '.save-off-marker').write_text('chunky=1')
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(self.commands, ['chunky pause', 'save-off', 'save-all flush', 'save-on', 'chunky continue'])
        self.assertFalse((self.server / '.save-off-marker').exists())

    def test_old_partial_files_are_cleaned(self):
        import os, time
        self.configure()
        stale = self.destination / 'cosmos-server-20000101-000000.tar.partial'
        stale.write_bytes(b'half copied')
        old = time.time() - 3 * 3600
        os.utime(stale, (old, old))
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertFalse(stale.exists())

    def test_idle_chunky_is_not_resumed(self):
        # nothing was paused, so nothing must be continued (a cancelled or finished task stays stopped)
        self.configure(online=True, chunky_running=False)
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertEqual(self.commands, ['chunky pause', 'save-off', 'save-all flush', 'save-on'])

    def test_tar_retry_then_success(self):
        # the first pack fails (a file changed while reading), the second succeeds
        self.configure(online=True)
        flag = self.root / 'failed-once'
        prefix = f"function tar {{ if (-not (Test-Path {quote(flag)})) {{ New-Item {quote(flag)} | Out-Null; $global:LASTEXITCODE=1; return }}; & tar.exe @args }}; "
        command = prefix + f'& {quote(SCRIPT)} -Server {quote(self.server)} -Dest @({quote(self.destination)}) -Stage {quote(self.root)} -RetryDelay 0'
        result = subprocess.run(['powershell.exe', '-NoProfile', '-Command', command], capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
        self.assertIn(b'retrying', result.stdout)
        self.assertEqual(len(list(self.destination.glob('*.tar'))), 1)
        self.assertEqual(self.commands[-1], 'chunky continue')


if __name__ == '__main__':
    unittest.main()
