import sys
import time

if sys.platform == "win32":
    import msvcrt
else:
    import tty
    import termios
    import select

class KeyDetection:
    def __init__(self):
        self.currentOS = sys.platform

        print(f"Running on {self.currentOS}")

    def getKey(self, timeout=0.1):
        """Return a key, or None if nothing was pressed within timeout."""
        if self.currentOS == "win32":
            end = time.time() + timeout
            while time.time() < end:
                if msvcrt.kbhit():
                    return msvcrt.getch().decode("utf-8", errors="ignore")
                time.sleep(0.01)
            return None
        else:
            fd = sys.stdin.fileno()
            old = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                ready, _, _ = select.select([sys.stdin], [], [], timeout)
                return sys.stdin.read(1) if ready else None
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old)