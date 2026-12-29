# UNAAA Word Blocker
A lightweight Windows desktop utility that gives you full control over what gets pasted on your computer. Add any word, character, or symbol to the block list and the program will silently monitor your clipboard in the background — automatically removing blocked content before it can be pasted anywhere.

## Features
- 🚫 Block any word, character, or symbol (e.g. `;` `:` or entire words)
- 👁️ Real-time clipboard monitoring running in the background
- 🔡 Case-sensitive or case-insensitive matching
- 💾 Remembers your block list after a restart
- 📋 Live activity log showing what was blocked and when
- 🎨 Clean and simple GUI — easy for anyone to use
- ⚡ Lightweight and fast — runs quietly without slowing your PC

## Requirements
- Python 3.x
- pyperclip
- Pillow

## Installation
```
pip install -r requirements.txt
```

## Run
```
python "UNAAA word blocker.py"
```

## Where the list is saved
In `%APPDATA%\UNAAA Word Blocker\settings.json`, as plain text. Do not add real passwords to the list.

## Build EXE
```
pip install pyinstaller
pyinstaller --onefile --windowed --name="UNAAA" "UNAAA word blocker.py"
```

## Developer
Made with ❤️ by **UNAAA**
