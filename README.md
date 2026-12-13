# Terminal Music Player

![Cross-platform check](https://github.com/Charapiti/Terminal-Music-Player/actions/workflows/test.yml/badge.svg)

A super simple music player that runs right in your terminal. Its only dependency is [pygame](https://www.pygame.org/), which handles audio playback. The interface is drawn with plain ANSI escape codes, so there is nothing else to install.

## Features

- Plays `.mp3` and `.wav` files
- Progress bar with elapsed and total time
- Playlist view that scrolls
- Remembers the last track you played
- Automatically moves to the next song when one finishes

## Platform support

Works on **Windows**, **macOS**, and **Linux**.

- **Windows** (10 or newer, for ANSI support in the console)
- **macOS** (Terminal, iTerm2, etc.)
- **Linux** (any standard terminal)

## Requirements

- Python 3.6+
- pygame

```bash
pip install pygame
```

## Setup

1. Put your `.mp3` / `.wav` files in a `music` folder next to the scripts (or change `music_directory` in `options.json`).
2. Run the player from the project folder:

```bash
python TerminalMusicPlayer.py
```

> Run it from the project folder so it can find `options.json`.

## Controls

| Key     | Action                                              |
|---------|-----------------------------------------------------|
| `w`/`s` | Move up / down (between the controls and playlist)  |
| `a`/`d` | Move left / right between the control buttons       |
| `Enter` | Press the highlighted button / play the highlighted track |
| `Space` | Pause / resume                                      |
| `q`     | Quit                                                |

## Configuration

Settings live in `options.json`:

```json
{
  "music_directory": "./music",
  "last_played_file": "song.mp3"
}
```

- `music_directory`: the folder the player scans for music.
- `last_played_file`: the track to start on. It is updated automatically as you listen.

## Project structure

| File                     | Purpose                                        |
|--------------------------|------------------------------------------------|
| `TerminalMusicPlayer.py` | Main entry point and playback logic            |
| `DrawingBoard.py`        | Draws the terminal UI and interprets key input |
| `KeyDetection.py`        | Cross-platform single-key input                |
| `MusicFileManager.py`    | Finds tracks and tracks the current one        |
| `options.json`           | Saved settings                                 |
