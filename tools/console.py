"""Wireless console for the pinball machine: the same output and commands as the Arduino Serial Monitor, over Wi-Fi.

    python tools/console.py                (finds the machine as pinball.local)
    python tools/console.py 192.168.1.50   (or use its IP, printed on USB at power-up)

Type a test-mode command (k 2, s 16, ?) and press Enter. Ctrl+C quits.
"""
import socket, sys, threading

host = sys.argv[1] if len(sys.argv) > 1 else "pinball.local"
try:
    s = socket.create_connection((host, 23), timeout=5)
except OSError as e:
    sys.exit(f"Can't reach {host}: {e}\nIs the machine on and on Wi-Fi? Try its IP address instead.")
s.settimeout(None)
print(f"Connected to {host}. Ctrl+C quits.")

def reader():
    while True:
        data = s.recv(1024)
        if not data:
            print("\nThe machine closed the connection (restarted, or another console connected)."); break
        sys.stdout.write(data.decode("utf-8", "replace")); sys.stdout.flush()
threading.Thread(target=reader, daemon=True).start()
try:
    for line in sys.stdin:
        s.sendall(line.rstrip("\r\n").encode() + b"\n")
except KeyboardInterrupt:
    pass
