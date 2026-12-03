import os
import shutil
import sys


class DrawingBoard:
    """Draws the music player UI in the terminal using plain ANSI escape codes.

    No third-party or curses dependency. The board draws into an in-memory
    grid of characters + styles, then writes the whole frame to the terminal
    in one go, so there is no flicker.

    The board only draws and interprets keys. The player pushes state in with
    setState(), passes keys to handleKey(), and reacts to the returned action.

    Navigation:
        w / s      move up / down (controls <-> playlist, and through the playlist)
        a / d      move left / right between the control buttons
        enter      activate the highlighted button / play the highlighted track
        space      pause / unpause from anywhere
        q          quit
    """

    # ANSI escape sequences
    ESC = "\033["
    ALT_SCREEN_ON = "\033[?1049h"
    ALT_SCREEN_OFF = "\033[?1049l"
    HIDE_CURSOR = "\033[?25l"
    SHOW_CURSOR = "\033[?25h"
    CLEAR_SCREEN = "\033[2J"
    RESET = "\033[0m"

    # Styles (SGR codes, can be combined with ";")
    NORMAL = ""
    BOLD = "1"
    DIM = "2"
    REVERSE = "7"
    CYAN = "36"
    GREEN = "32"
    YELLOW = "33"

    # (action name, label). The "toggle" label is swapped for Play/Pause when drawn.
    CONTROLS = [
        ("prev", "|<< Prev"),
        ("toggle", "Pause"),
        ("next", "Next >>|"),
        ("quit", "Quit"),
    ]

    # Layout rows
    ROW_TITLE = 0
    ROW_NOW_PLAYING = 2
    ROW_PROGRESS = 3
    ROW_CONTROLS = 5
    ROW_PLAYLIST_HEADER = 7
    ROW_PLAYLIST_START = 8

    MIN_HEIGHT = 14
    MIN_WIDTH = 44

    def __init__(self):
        # Player state (filled in by setState)
        self.tracks = []
        self.currentIndex = 0
        self.nowPlaying = ""
        self.elapsed = 0.0
        self.duration = 0.0
        self.paused = False

        # UI state
        self.focus = "controls"   # "controls" or "playlist"
        self.controlIndex = 1     # start on play/pause
        self.playlistIndex = 0
        self.scrollOffset = 0

        # Frame buffer
        self.width = 0
        self.height = 0
        self.cells = []
        self.styles = []

    # ------------------------------------------------------------------
    # Terminal setup / teardown
    # ------------------------------------------------------------------
    def open(self):
        if sys.platform == "win32":
            os.system("")  # enables ANSI escape processing in Windows 10+ consoles
        self.writeRaw(self.ALT_SCREEN_ON + self.HIDE_CURSOR + self.CLEAR_SCREEN)

    def close(self):
        self.writeRaw(self.RESET + self.SHOW_CURSOR + self.ALT_SCREEN_OFF)

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

    def writeRaw(self, text):
        sys.stdout.write(text)
        sys.stdout.flush()

    def setState(self, tracks=None, currentIndex=None, nowPlaying=None,
                 elapsed=None, duration=None, paused=None):
        """Update whatever the player passes in; leave the rest alone."""
        if tracks is not None:
            self.tracks = tracks
        if currentIndex is not None:
            self.currentIndex = currentIndex
        if nowPlaying is not None:
            self.nowPlaying = nowPlaying
        if elapsed is not None:
            self.elapsed = elapsed
        if duration is not None:
            self.duration = duration
        if paused is not None:
            self.paused = paused

    # ------------------------------------------------------------------
    # Frame buffer
    # ------------------------------------------------------------------
    def beginFrame(self):
        """Start a new blank frame, adapting to the current terminal size."""
        size = shutil.get_terminal_size(fallback=(80, 24))
        if size.columns != self.width or size.lines != self.height:
            self.width, self.height = size.columns, size.lines
            self.writeRaw(self.CLEAR_SCREEN)  # size changed: wipe leftovers
        self.cells = [[" "] * self.width for _ in range(self.height)]
        self.styles = [[""] * self.width for _ in range(self.height)]

    def write(self, y, x, text, style=""):
        """Put text into the frame, clipped to the screen."""
        if y < 0 or y >= self.height:
            return
        for i, ch in enumerate(text):
            col = x + i
            if 0 <= col < self.width:
                self.cells[y][col] = ch
                self.styles[y][col] = style

    def render(self):
        """Send the finished frame to the terminal in one write."""
        out = []
        for y in range(self.height):
            out.append(f"{self.ESC}{y + 1};1H")
            current = None
            for x in range(self.width):
                style = self.styles[y][x]
                if style != current:
                    out.append(self.RESET + (f"{self.ESC}{style}m" if style else ""))
                    current = style
                out.append(self.cells[y][x])
            out.append(self.RESET)
        self.writeRaw("".join(out))

    # ------------------------------------------------------------------
    # Small helpers
    # ------------------------------------------------------------------
    def formatTime(self, seconds):
        seconds = max(0, int(seconds))
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def centerX(self, text, width):
        return max(0, (width - len(text)) // 2)

    # ------------------------------------------------------------------
    # Drawing pieces (each draws one thing)
    # ------------------------------------------------------------------
    def drawBorder(self):
        w, h = self.width, self.height
        self.write(0, 0, "┌" + "─" * (w - 2) + "┐")
        for y in range(1, h - 1):
            self.write(y, 0, "│")
            self.write(y, w - 1, "│")
        self.write(h - 1, 0, "└" + "─" * (w - 2) + "┘")

    def drawTitle(self, width):
        title = " Terminal Music Player "
        self.write(self.ROW_TITLE, self.centerX(title, width), title,
                   f"{self.BOLD};{self.CYAN}")

    def drawNowPlaying(self, width):
        status = "Paused" if self.paused else "Now Playing"
        label = f"{status}: {self.nowPlaying}"
        maxLen = width - 4
        if len(label) > maxLen:
            label = label[: maxLen - 3] + "..."
        self.write(self.ROW_NOW_PLAYING, self.centerX(label, width), label, self.BOLD)

    def drawProgressBar(self, y, width):
        """Draws:  01:23 [██████░░░░░░░░] 03:45"""
        elapsedText = self.formatTime(self.elapsed)
        durationText = self.formatTime(self.duration)
        barWidth = width - len(elapsedText) - len(durationText) - 10
        if barWidth < 5:
            return

        ratio = 0 if self.duration <= 0 else min(1.0, self.elapsed / self.duration)
        filled = int(barWidth * ratio)

        x = 3
        self.write(y, x, elapsedText)
        x += len(elapsedText) + 1
        self.write(y, x, "[")
        self.write(y, x + 1, "█" * filled, self.GREEN)
        self.write(y, x + 1 + filled, "░" * (barWidth - filled))
        self.write(y, x + 1 + barWidth, "]")
        self.write(y, x + barWidth + 3, durationText)

    def drawControls(self, y, width):
        labels = []
        for action, label in self.CONTROLS:
            if action == "toggle":
                label = "Play" if self.paused else "Pause"
            labels.append(f" {label} ")

        gap = 2
        totalWidth = sum(len(l) for l in labels) + gap * (len(labels) - 1)
        x = max(0, (width - totalWidth) // 2)

        for i, label in enumerate(labels):
            selected = self.focus == "controls" and i == self.controlIndex
            style = f"{self.REVERSE};{self.BOLD}" if selected else self.NORMAL
            self.write(y, x, label, style)
            x += len(label) + gap

    def drawPlaylist(self, startY, height, width):
        self.write(self.ROW_PLAYLIST_HEADER, 3, "Playlist", f"{self.BOLD};{self.YELLOW}")
        if height <= 0:
            return
        if not self.tracks:
            self.write(startY, 3, "(no music files found)")
            return

        # Keep the highlighted row inside the visible window
        if self.playlistIndex < self.scrollOffset:
            self.scrollOffset = self.playlistIndex
        elif self.playlistIndex >= self.scrollOffset + height:
            self.scrollOffset = self.playlistIndex - height + 1

        maxLen = width - 6
        for row in range(height):
            i = self.scrollOffset + row
            if i >= len(self.tracks):
                break
            marker = ">" if i == self.currentIndex else " "
            line = f"{marker} {i + 1:>2}. {self.tracks[i]}"
            if len(line) > maxLen:
                line = line[: maxLen - 3] + "..."
            selected = self.focus == "playlist" and i == self.playlistIndex
            if selected:
                style = self.REVERSE
            elif i == self.currentIndex:
                style = self.GREEN
            else:
                style = self.NORMAL
            self.write(startY + row, 3, line.ljust(maxLen), style)

    def drawHelp(self, y, width):
        helpText = "w/s: up/down  a/d: left/right  enter: select  space: pause  q: quit"
        if len(helpText) > width - 4:
            helpText = "wasd: move  enter: select  space: pause  q: quit"
        self.write(y, self.centerX(helpText, width), helpText, self.DIM)

    def drawTooSmall(self):
        self.write(0, 0, f"Terminal too small. Need {self.MIN_WIDTH}x{self.MIN_HEIGHT}.")

    # ------------------------------------------------------------------
    # The menu: composes the pieces above
    # ------------------------------------------------------------------
    def drawMenu(self):
        self.beginFrame()
        if self.height < self.MIN_HEIGHT or self.width < self.MIN_WIDTH:
            self.drawTooSmall()
        else:
            self.drawBorder()
            self.drawTitle(self.width)
            self.drawNowPlaying(self.width)
            self.drawProgressBar(self.ROW_PROGRESS, self.width)
            self.drawControls(self.ROW_CONTROLS, self.width)
            playlistHeight = self.height - self.ROW_PLAYLIST_START - 2  # room for help + border
            self.drawPlaylist(self.ROW_PLAYLIST_START, playlistHeight, self.width)
            self.drawHelp(self.height - 2, self.width)
        self.render()

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    def handleKey(self, key):
        """Handle one key (a character from KeyDetection.getKey()).

        Returns an action or None:
            ("quit",) ("prev",) ("next",) ("toggle",) ("play", trackIndex)
        """
        if not key:  # None (timeout) or empty string (unsupported key)
            return None

        if key in ("q", "Q", "\x03"):
            return ("quit",)
        if key == " ":
            return ("toggle",)

        key = key.lower()
        if key == "w":
            self.moveUp()
        elif key == "s":
            self.moveDown()
        elif key == "a":
            self.moveLeft()
        elif key == "d":
            self.moveRight()
        elif key in ("\r", "\n"):
            return self.activate()
        return None

    def moveUp(self):
        if self.focus == "playlist":
            if self.playlistIndex > 0:
                self.playlistIndex -= 1
            else:
                self.focus = "controls"

    def moveDown(self):
        if self.focus == "controls":
            if self.tracks:
                self.focus = "playlist"
                self.playlistIndex = self.currentIndex
        elif self.playlistIndex < len(self.tracks) - 1:
            self.playlistIndex += 1

    def moveLeft(self):
        if self.focus == "controls":
            self.controlIndex = (self.controlIndex - 1) % len(self.CONTROLS)

    def moveRight(self):
        if self.focus == "controls":
            self.controlIndex = (self.controlIndex + 1) % len(self.CONTROLS)

    def activate(self):
        if self.focus == "controls":
            return (self.CONTROLS[self.controlIndex][0],)
        if self.tracks:
            return ("play", self.playlistIndex)
        return None