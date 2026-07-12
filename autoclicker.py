import sys
import os
import time
import tkinter as tk
from threading import Thread
from pynput.mouse import Controller, Button
from pynput.keyboard import Listener, Key, KeyCode

mouse = Controller()

clicking = False
ctrl_held = False
clicks = 0
start_time = None
delay = 0.05

BG = "#000000"
FG = "#ffffff"
ENTRY_BG = "#1a1a1a"
ENTRY_FG = "#ffffff"

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(__file__), relative_path)

def clicker():
    global clicks
    while True:
        if clicking:
            mouse.click(Button.left)
            clicks += 1
            time.sleep(delay)
        else:
            time.sleep(0.05)

def toggle_clicker():
    global clicking, start_time, clicks
    clicking = not clicking
    if clicking:
        start_time = time.time()
        status_var.set("Status: ON")
    else:
        duration = time.time() - start_time if start_time else 0
        if clicks % 2 == 0 and clicks > 0:
            clicks += 1
            mouse.click(Button.left)
        cps = clicks / duration if duration > 0 else 0
        status_var.set(f"Status: OFF | CPS: {cps:.1f}")
        clicks = 0
        start_time = None

def on_press(key):
    global ctrl_held
    if key in (Key.ctrl_l, Key.ctrl_r):
        ctrl_held = True
    if ctrl_held and key == KeyCode(char='\x11'):
        root.after(0, toggle_clicker)

def on_release(key):
    global ctrl_held
    if key in (Key.ctrl_l, Key.ctrl_r):
        ctrl_held = False

def update_delay(*args):
    global delay
    try:
        delay = float(delay_var.get())
    except ValueError:
        pass

# ---------------------------
# GUI
# ---------------------------
root = tk.Tk()
root.title("Click Click Click Sahur")
root.geometry("480x220")
root.minsize(320, 220)
root.resizable(True, True)
root.configure(bg=BG)

try:
    root.iconbitmap(resource_path("icon.ico"))
except Exception:
    pass

root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

frame = tk.Frame(root, bg=BG)
frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
frame.columnconfigure(0, weight=1)

status_var = tk.StringVar(value="Status: OFF")
delay_var = tk.StringVar(value="0.05")

tk.Label(frame, text="Click Delay (seconds)", font=("Helvetica", 13),
         bg=BG, fg=FG).grid(row=0, column=0, pady=(0, 4), sticky="ew")

delay_entry = tk.Entry(frame, textvariable=delay_var, font=("Helvetica", 13),
                       justify="center", bg=ENTRY_BG, fg=ENTRY_FG,
                       insertbackground=FG, relief="flat", bd=4)
delay_entry.grid(row=1, column=0, sticky="ew", ipady=4)

delay_var.trace_add("write", update_delay)

tk.Label(frame, textvariable=status_var, font=("Helvetica", 13),
         bg=BG, fg=FG).grid(row=3, column=0, sticky="ew", pady=(0, 8))

tk.Label(frame, text="Hotkey: Ctrl + Q", font=("Helvetica", 11),
         bg=BG, fg="#FFFFFF").grid(row=4, column=0, sticky="ew")

Thread(target=clicker, daemon=True).start()
Listener(on_press=on_press, on_release=on_release).start()

root.mainloop()
