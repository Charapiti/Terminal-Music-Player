import KeyDetection
from MusicFileManager import MusicFileManager
import pygame
import time



class TerminalMusicPlayer:
    def __init__(self):
        self.key_detector = KeyDetection.KeyDetection()
        self.music_manager = MusicFileManager()
        self.paused = False
        pygame.mixer.init()
        pygame.mixer.music.load(self.music_manager.getCurrentFile())
        pygame.mixer.music.set_volume(1)

    def printMenu(self):
        print("menu")
        print("q: quit")
        print("n: next")
        print("p: previous")
        print("space: pause/unpause")

    def play(self):
        self.printMenu()
        pygame.mixer.music.load(self.music_manager.getCurrentFile())
        pygame.mixer.music.play()
        

    def start(self):
        print("Now Playing: " + self.music_manager.getCurrentFileName())
        self.play()

        while True:
            key = self.key_detector.getKey()
            if key in ("q", "\x03"):
                break
            elif key == "n":
                self.music_manager.nextFile()
                print("Playing: " + self.music_manager.getCurrentFileName())
                self.play()
            elif key == "p":
                self.music_manager.previousFile()
                print("Playing: " + self.music_manager.getCurrentFileName())
                self.play()
            elif key == " ":
                if self.paused:
                    pygame.mixer.music.unpause()
                    self.paused = False
                else:
                    pygame.mixer.music.pause()
                    self.paused = True

            if not self.paused and not pygame.mixer.music.get_busy():
                self.music_manager.nextFile()
                print("Playing: " + self.music_manager.getCurrentFileName())
                self.play()


if __name__ == "__main__":
    player = TerminalMusicPlayer()
    player.start()
