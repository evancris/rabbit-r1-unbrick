"""Wait for the MediaTek preloader port (0e8d:2000) and send FASTBOOT.

Only opens the port that macOS lists under the "MT65xx Preloader" USB device.
Sends nothing except the 8-byte FASTBOOT command that Rabbit's web tool sends.
"""
import os, re, select, subprocess, sys, termios, time, tty


def preloader_port():
    out = subprocess.run(["ioreg", "-r", "-n", "MT65xx Preloader", "-l", "-w0"],
                         capture_output=True, text=True).stdout
    if '"idVendor" = 3725' not in out or '"idProduct" = 8192' not in out:
        return None
    m = re.search(r'"IOCalloutDevice" = "(/dev/cu\.usbmodem[^"]+)"', out)
    return m.group(1) if m else None


def fastboot_devices():
    return subprocess.run(["fastboot", "devices"], capture_output=True,
                          text=True).stdout.strip()


def stamp(msg):
    print(time.strftime("%T"), msg, flush=True)


deadline = time.time() + 100
attempt = 0
while time.time() < deadline and attempt < 4:
    port = preloader_port()
    if not port:
        time.sleep(0.05)
        continue
    attempt += 1
    stamp(f"attempt {attempt}: {port}")
    got = b""
    try:
        fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            tty.setraw(fd)
            attrs = termios.tcgetattr(fd)
            attrs[4] = attrs[5] = termios.B115200
            termios.tcsetattr(fd, termios.TCSANOW, attrs)
            os.write(fd, b"FASTBOOT")
            end = time.time() + 1.5
            while time.time() < end:
                if select.select([fd], [], [], 0.1)[0]:
                    got += os.read(fd, 256)
        finally:
            os.close(fd)
    except OSError as e:
        stamp(f"port closed: {e}")
    stamp(f"reply: {got[:80]!r}")
    end = time.time() + 12
    while time.time() < end:
        if fastboot_devices():
            stamp("fastboot device found")
            sys.exit(0)
        if attempt < 4 and time.time() > end - 5 and preloader_port():
            break
        time.sleep(0.3)
stamp("no fastboot device")
sys.exit(1)
