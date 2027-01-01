"""Run the episode software against a local Pico USB peer, never a real board."""
import os
from pathlib import Path
import pty
import shutil
import subprocess
import sys
import tempfile
import tty

from cvmproject import BIN
from studio_session import Session
from studio_firmware import monitor_image
from studio_monitor_client import Client


def run(peer, image):
    """Read through the ECO transition with a negative Celsius fixture."""
    master, slave = pty.openpty()
    tty.setraw(slave)
    proc = subprocess.Popen([peer, 'aht_live'], stdin=master, stdout=master)
    try:
        expected = b'77.0 F\n50.0 % RH\n' * 4 + b'31.5 F\n39.3 % RH\n' + b'77.0 F\n50.0 % RH\n' * 2
        with Client(BIN, None, port=os.ttyname(slave)) as client:
            client.request('RUN', client.upload(image, ram=True))
            data = bytearray()
            for _ in range(5000):
                data.extend(client.read())
                if len(data) >= len(expected):
                    break
            assert data.startswith(expected), (data[:160], client.request('STATUS'))
            client.request('STOP')
    finally:
        proc.terminate()
        proc.wait(timeout=5)
        os.close(master)
        os.close(slave)


def check(folder, peer):
    """Build isolated copies so USB preferences stay out of the package."""
    for cpu in ('arm', 'riscv'):
        data = monitor_image(folder/'firmware', '0.1.20', cpu)
        payload = b''.join(data[i+32:i+288] for i in range(0, len(data), 512))
        assert b'SLEEP1' in payload and b'allowed=48,3c,3d,38' in payload
        assert (b"Episode 006 latch GP14/GP15" in payload) == folder.name.startswith("CVM-006-")
    with tempfile.TemporaryDirectory() as tmp:
        for language in ('C', 'BASIC'):
            root = Path(tmp)/language
            shutil.copytree(folder/'software'/language, root)
            session = Session(root/'project.json')
            for config in ('Debug', 'Release'):
                session.configure(config, 'sim-pico2', usb=True)
                plan = session.load()
                assert plan.usb
                image = root/'app.cvm'
                subprocess.run(plan.compile(image), check=True)
                run(peer, image)
                print(language, config, 'passed')


if __name__ == '__main__':
    check(Path(sys.argv[1]), sys.argv[2])
