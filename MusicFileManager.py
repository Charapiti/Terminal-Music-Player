import os
import json

class MusicFileManager:
    def __init__(self):
        self.options = json.load(open("options.json"))
        self.directory = self.options["music_directory"]
        self.musicFiles = sorted([f for f in os.listdir(self.directory) if f.endswith(('.mp3', '.wav'))])
        self.loop = self.options["loop"]
        self.currentFile = self.options["last_played_file"]
        self.currentFileIndex = self.musicFiles.index(self.currentFile) if self.currentFile in self.musicFiles else 0

    def getCurrentFile(self):
        return os.path.join(self.directory, self.musicFiles[self.currentFileIndex])

    def getCurrentFileName(self):
        return self.musicFiles[self.currentFileIndex]

    def setCurrentFile(self, file):
        self.currentFile = self.directory, file
        self.currentFileIndex = self.musicFiles.index(file)
        self.options["last_played_file"] = file
        json.dump(self.options, open("options.json", "w"))

    def nextFile(self):
        self.currentFileIndex = (self.currentFileIndex + 1) % len(self.musicFiles)
        self.currentFile = self.musicFiles[self.currentFileIndex]
        self.last_played_file = self.currentFile
        self.options["last_played_file"] = self.last_played_file
        json.dump(self.options, open("options.json", "w"))

    def previousFile(self):
        self.currentFileIndex = (self.currentFileIndex - 1) % len(self.musicFiles)
        self.currentFile = self.musicFiles[self.currentFileIndex]
        self.last_played_file = self.currentFile
        self.options["last_played_file"] = self.last_played_file
        json.dump(self.options, open("options.json", "w"))