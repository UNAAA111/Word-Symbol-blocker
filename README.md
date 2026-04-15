# UNAAA Word Blocker
A lightweight Windows clipboard monitor that automatically removes blocked words and characters before you can paste them.
Here's a GitHub-ready description:


A lightweight Windows desktop utility that gives you full control over what gets pasted on your computer. Add any word, character, or symbol to the block list and the program will silently monitor your clipboard in the background — automatically removing blocked content before it can be pasted anywhere.

## Features
- 🚫 Block any word, character, or symbol (e.g. `;` `:` or entire words)
- 👁️ Real-time clipboard monitoring running in the background
- 🔡 Case-sensitive or case-insensitive matching
- 📋 Live activity log showing what was blocked and when
- 🎨 Clean and simple GUI — easy for anyone to use
- ⚡ Lightweight and fast — runs quietly without slowing your PC

## Requirements
- Python 3.x
- pyperclip
- Pillow

## Installation
```
pip install pyperclip pillow
```

## Run
```
python "user word remover.py"
```

## Build EXE
```
pyinstaller --onefile --windowed --icon="ulogo.ico" --name="UNAAA" "user word remover.py"
```

## Developer
Made with ❤️ by **UNAAA**

---

Isko apne GitHub repository mein `README.md` file banao aur yeh text paste kar do! 😊
