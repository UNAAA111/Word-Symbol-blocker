import tkinter as tk
from tkinter import ttk, messagebox
from PIL import ImageTk, Image
import json
import os
import pyperclip
import re
from pathlib import Path

LOGO_PATH = Path(__file__).with_name("ulogo.png")
SETTINGS_PATH = Path(os.environ.get("APPDATA", Path.home())) / "UNAAA Word Blocker" / "settings.json"

class ClipboardBlockerApp:
    def __init__(self, root):
        self.root = root
        self.root.title(" UNAAA Word Blocker")
        self.root.geometry("520x580")
        self.root.resizable(False, False)
        self.root.configure(bg="#bdc3c7")

        self.blocked_items = []
        self.monitoring = False
        self.next_check = None
        self.last_checked = None
        self.last_error = ""

        self.build_ui()

    def build_ui(self):
        # ── Title ──────────────────────────────────────────────
        title_frame = tk.Frame(self.root, bg="#080707", pady=14)
        title_frame.pack(fill="x")

    # Right side - logo (optional)
        if LOGO_PATH.exists():
            logo = ImageTk.PhotoImage(Image.open(LOGO_PATH).resize((80, 80)))
            tk.Label(title_frame, image=logo, bg="#080707").pack(side="right", padx=50)
            self.root.logo = logo

    # Left side - text  
        text_frame = tk.Frame(title_frame, bg="#080707")
        text_frame.pack(side="left", expand=True)

        tk.Label(
            text_frame, text="UNAAA Word Blocker",
            font=("Segoe UI", 16, "bold"),
            bg="#080707", fg="white"
        ).pack(anchor="center")
        tk.Label(
            text_frame, text="Words/characters added here won't be pasteable",
            font=("Segoe UI", 9),
            bg="#080707", fg="#bdc3c7"
        ).pack(anchor="center")
        # ── Add blocked item ───────────────────────────────────
        add_frame = tk.LabelFrame(
            self.root, text=" Add Blocked Word / Character ",
            font=("Segoe UI", 9, "bold"),
            bg="#f5f5f5", fg="#2c3e50",
            padx=12, pady=10
        )
        add_frame.pack(fill="x", padx=16, pady=(14, 6))

        input_row = tk.Frame(add_frame, bg="#f5f5f5")
        input_row.pack(fill="x")

        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            input_row, textvariable=self.entry_var,
            font=("Segoe UI", 11),
            relief="solid", bd=1,
            bg="white", fg="#2c3e50",
            insertbackground="#2c3e50"
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.entry.bind("<Return>", lambda e: self.add_blocked())

        tk.Button(
            input_row, text="  Add  ",
            font=("Segoe UI", 10, "bold"),
            bg="#2980b9", fg="white",
            activebackground="#1a6fa3",
            relief="flat", cursor="hand2",
            command=self.add_blocked, padx=8
        ).pack(side="left", padx=(8, 0), ipady=5)

        # Case sensitive checkbox
        self.case_sensitive = tk.BooleanVar(value=False)
        tk.Checkbutton(
            add_frame, text="Case sensitive matching",
            variable=self.case_sensitive, command=self.save_settings,
            font=("Segoe UI", 9),
            bg="#f5f5f5", fg="#555",
            activebackground="#f5f5f5"
        ).pack(anchor="w", pady=(6, 0))

        # ── Blocked list ───────────────────────────────────────
        list_frame = tk.LabelFrame(
            self.root, text=" Blocked Items ",
            font=("Segoe UI", 9, "bold"),
            bg="#f5f5f5", fg="#2c3e50",
            padx=12, pady=8
        )
        list_frame.pack(fill="both", expand=True, padx=16, pady=6)

        list_row = tk.Frame(list_frame, bg="#f5f5f5")
        list_row.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_row)
        scrollbar.pack(side="right", fill="y")

        self.listbox = tk.Listbox(
            list_row,
            font=("Segoe UI", 11),
            bg="white", fg="#2c3e50",
            selectbackground="#2980b9",
            selectforeground="white",
            relief="solid", bd=1,
            yscrollcommand=scrollbar.set,
            activestyle="none"
        )
        self.listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)

        tk.Button(
            list_frame, text="Remove Selected",
            font=("Segoe UI", 9),
            bg="#e74c3c", fg="white",
            activebackground="#c0392b",
            relief="flat", cursor="hand2",
            command=self.remove_selected, padx=6
        ).pack(anchor="e", pady=(6, 0), ipady=3)

        # ── Monitor toggle ─────────────────────────────────────
        ctrl_frame = tk.Frame(self.root, bg="#f5f5f5")
        ctrl_frame.pack(fill="x", padx=16, pady=(4, 0))

        self.toggle_btn = tk.Button(
            ctrl_frame, text="▶  Start Monitoring",
            font=("Segoe UI", 11, "bold"),
            bg="#27ae60", fg="white",
            activebackground="#1e8449",
            relief="flat", cursor="hand2",
            command=self.toggle_monitoring,
            padx=12
        )
        self.toggle_btn.pack(side="left", ipady=6)

        self.status_var = tk.StringVar(value="Monitoring: OFF")
        self.status_label = tk.Label(
            ctrl_frame, textvariable=self.status_var,
            font=("Segoe UI", 10, "bold"),
            bg="#f5f5f5", fg="#e74c3c"
        )
        self.status_label.pack(side="left", padx=14)

        # ── Log ────────────────────────────────────────────────
        log_frame = tk.LabelFrame(
            self.root, text=" Activity Log ",
            font=("Segoe UI", 9, "bold"),
            bg="#f5f5f5", fg="#2c3e50",
            padx=8, pady=6
        )
        log_frame.pack(fill="x", padx=16, pady=(8, 14))

        self.log_text = tk.Text(
            log_frame,
            height=5,
            font=("Consolas", 9),
            bg="#1e1e1e", fg="#00ff88",
            relief="flat", state="disabled",
            wrap="word"
        )
        self.log_text.pack(fill="x")

        self.log("App started. Add blocked items and press Start.")
        self.load_settings()

    # ── Helpers ────────────────────────────────────────────────

    def log(self, msg):
        self.log_text.config(state="normal")
        self.log_text.insert("end", f"› {msg}\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def load_settings(self):
        try:
            saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            items, case_sensitive = [str(i) for i in saved["blocked_items"]], bool(saved["case_sensitive"])
        except FileNotFoundError:
            return
        except (OSError, ValueError, KeyError, TypeError):
            self.log("The saved list could not be read. Starting with an empty one.")
            return
        self.case_sensitive.set(case_sensitive)
        for item in items:
            self.show_item(item)
        if items:
            self.log(f"Loaded {len(items)} saved item(s).")

    def save_settings(self):
        saved = {"blocked_items": self.blocked_items, "case_sensitive": self.case_sensitive.get()}
        try:
            SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
            SETTINGS_PATH.write_text(json.dumps(saved, indent=2), encoding="utf-8")
        except OSError as e:
            self.log(f"The list could not be saved: {e}")

    def show_item(self, val):
        self.blocked_items.append(val)
        self.listbox.insert("end", repr(val) if len(val) == 1 and val in '\\"\'' else val)

    def add_blocked(self):
        val = self.entry_var.get().strip()
        if not val:
            return
        if val in self.blocked_items:
            messagebox.showinfo("Already Added", f'"{val}" is already in the blocked list.')
            return
        self.show_item(val)
        self.save_settings()
        self.entry_var.set("")
        self.entry.focus()
        self.log(f'Blocked: "{val}"')

    def remove_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        item = self.blocked_items.pop(idx)
        self.listbox.delete(idx)
        self.save_settings()
        self.log(f'Removed block: "{item}"')

    def toggle_monitoring(self):
        if self.monitoring:
            self.monitoring = False
            self.root.after_cancel(self.next_check)
            self.toggle_btn.config(text="▶  Start Monitoring", bg="#27ae60", activebackground="#1e8449")
            self.status_var.set("Monitoring: OFF")
            self.status_label.config(fg="#e74c3c")
            self.log("Monitoring stopped.")
        else:
            if not self.blocked_items:
                messagebox.showwarning("No Blocked Items", "Add at least one word or character to block first.")
                return
            self.monitoring = True
            self.toggle_btn.config(text="⏹  Stop Monitoring", bg="#e74c3c", activebackground="#c0392b")
            self.status_var.set("Monitoring: ON")
            self.status_label.config(fg="#27ae60")
            self.log("Monitoring started — clipboard is being watched.")
            self.check_clipboard()

    def contains_blocked(self, text):
        """Return list of blocked items found in text."""
        found = []
        for item in self.blocked_items:
            if self.case_sensitive.get():
                if item in text:
                    found.append(item)
            else:
                if item.lower() in text.lower():
                    found.append(item)
        return found

    def clean_text(self, text):
        """Remove all blocked items, including any that form when others are removed."""
        flags = 0 if self.case_sensitive.get() else re.IGNORECASE
        previous = None
        while text != previous:
            previous = text
            for item in self.blocked_items:
                text = re.sub(re.escape(item), "", text, flags=flags)
        return text

    def check_clipboard(self):
        """Clean the clipboard once, then look again in 0.3 seconds."""
        try:
            current = pyperclip.paste()
            settings = (list(self.blocked_items), self.case_sensitive.get())
            if (current, settings) != self.last_checked:
                found = self.contains_blocked(current)
                if found:
                    current = self.clean_text(current)
                    pyperclip.copy(current)
                    summary = ", ".join(f'"{f}"' for f in found)
                    self.log(f"Blocked and cleaned: {summary}")
                self.last_checked = (current, settings)  # only after it worked, so a failure is tried again
            self.last_error = ""
        except pyperclip.PyperclipException as e:  # often another app is using the clipboard
            if str(e) != self.last_error:
                self.last_error = str(e)
                self.log(f"Clipboard not available, trying again: {e}")
        finally:
            self.next_check = self.root.after(300, self.check_clipboard)


if __name__ == "__main__":
    try:
        import pyperclip
    except ImportError:
        import subprocess, sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyperclip"])
        import pyperclip

    root = tk.Tk()
    app = ClipboardBlockerApp(root)
    root.mainloop()

