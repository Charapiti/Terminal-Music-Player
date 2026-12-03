import KeyDetection
import MusicFileManager
import pygame
import time


def main():
    key_detector = KeyDetection.KeyDetection()
    music_manager = MusicFileManager.MusicFileManager()
    paused = False

    print("menu")
    print("q: quit")
    print("n: next")
    print("p: previous")
    print("space: pause/unpause")
    
    pygame.mixer.init()
    pygame.mixer.music.load(music_manager.getCurrentFile())
    pygame.mixer.music.set_volume(1)
    pygame.mixer.music.play()

    while True:
        key = key_detector.getKey()
        if key in ("q", "\x03"):
            break
        elif key == "n":
            music_manager.nextFile()
            print("Playing: " + music_manager.getCurrentFile())
            play(music_manager)
        elif key == "p":
            music_manager.previousFile()
            print("Playing: " + music_manager.getCurrentFile())
            play(music_manager)
        elif key == " ":
            if paused:
                pygame.mixer.music.unpause()
                paused = False
            else:
                pygame.mixer.music.pause()
                paused = True

        if not paused and not pygame.mixer.music.get_busy():
            print("Playing: " + music_manager.getCurrentFile())
            play(music_manager)


def play(manager):
    pygame.mixer.music.load(manager.getCurrentFile())
    pygame.mixer.music.play()


if __name__ == "__main__":
    main()
