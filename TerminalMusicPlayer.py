import pygame
import KeyDetection
import MusicFileManager
from DrawingBoard import DrawingBoard


class TerminalMusicPlayer:
    def __init__(self):
        self.key_detector = KeyDetection.KeyDetection()
        self.music_manager = MusicFileManager.MusicFileManager()
        self.board = DrawingBoard()
        self.paused = False
        self.duration = 0.0
        pygame.mixer.init()
        pygame.mixer.music.set_volume(1)

    def play(self):
        path = self.music_manager.getCurrentFile()
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
        self.paused = False
        try:
            self.duration = pygame.mixer.Sound(path).get_length()
        except pygame.error:
            self.duration = 0.0

    def togglePause(self):
        if self.paused:
            pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()
        self.paused = not self.paused

    def getElapsed(self):
        # get_pos() returns ms of playback (not counting paused time), or -1
        return max(0, pygame.mixer.music.get_pos()) / 1000

    def updateBoard(self):
        self.board.setState(
            tracks=self.music_manager.musicFiles,
            currentIndex=self.music_manager.currentFileIndex,
            nowPlaying=self.music_manager.getCurrentFileName(),
            elapsed=self.getElapsed(),
            duration=self.duration,
            paused=self.paused,
        )

    def start(self):
        self.play()

        with self.board:  # switches to a clean screen and restores the terminal on exit
            while True:
                self.updateBoard()
                self.board.drawMenu()

                key = self.key_detector.getKey()   # waits up to 0.1s, None if nothing pressed
                action = self.board.handleKey(key)

                if action is not None:
                    name = action[0]
                    if name == "quit":
                        break
                    elif name == "next":
                        self.music_manager.nextFile()
                        self.play()
                    elif name == "prev":
                        self.music_manager.previousFile()
                        self.play()
                    elif name == "toggle":
                        self.togglePause()
                    elif name == "play":
                        self.music_manager.setCurrentFile(self.music_manager.musicFiles[action[1]])
                        self.play()

                # Song finished on its own -> go to the next one
                if not self.paused and not pygame.mixer.music.get_busy():
                    self.music_manager.nextFile()
                    self.play()

        pygame.mixer.music.stop()


if __name__ == "__main__":
    player = TerminalMusicPlayer()
    player.start()