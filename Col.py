import tkinter as tk
from tkinter import font
import time
from collections import deque
from pynput import mouse
import psutil
import os


class ColGMDInterigation:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ColGMD's Interigation")

        # --- Window Setup ---
        self.root.geometry("+50+50")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        # Transparency settings
        self.root.config(bg='#123456')
        self.root.attributes("-transparentcolor", "#123456")

        # Variables for dragging
        self._offset_x = 0
        self._offset_y = 0

        # --- Data Tracking ---
        self.click_times = deque()
        self.last_time = time.time()

        # --- UI Styling ---
        self.setup_ui()

        # --- Mouse Listener (for CPS) ---
        self.listener = mouse.Listener(on_click=self.on_click)
        self.listener.start()

        # --- Run ---
        self.update_loop()
        self.root.mainloop()

    def setup_ui(self):
        # Main background container
        self.main_frame = tk.Frame(
            self.root,
            bg='black',
            highlightbackground="#ff4b2b",
            highlightthickness=2,
            bd=0
        )
        self.main_frame.pack(padx=5, pady=5)

        # Title Bar / Top Row (Close Button)
        self.top_bar = tk.Frame(self.main_frame, bg="black")
        self.top_bar.pack(fill="x", padx=5, pady=2)

        # Close Button [X]
        self.close_btn = tk.Label(
            self.top_bar,
            text="✕",
            fg="#ff4b2b",
            bg="black",
            font=("Arial", 10, "bold"),
            cursor="hand2"
        )
        self.close_btn.pack(side="right")
        self.close_btn.bind("<Button-1>", lambda e: self.quit_app())

        # Visual Hover Effect for Close Button
        self.close_btn.bind("<Enter>", lambda e: self.close_btn.config(fg="white", bg="#ff4b2b"))
        self.close_btn.bind("<Leave>", lambda e: self.close_btn.config(fg="#ff4b2b", bg="black"))

        # Colors
        color_main = "#ff4b2b"
        color_text = "#ff8c69"

        # Fonts
        self.title_font = font.Font(family="Segoe UI", size=11, weight="bold")
        self.stats_font = font.Font(family="Segoe UI", size=13, weight="bold")

        # Greeting Label
        self.greeting_var = tk.StringVar(value="Hello User!")
        self.greeting_label = tk.Label(
            self.main_frame,
            textvariable=self.greeting_var,
            fg=color_main,
            bg="black",
            font=self.title_font
        )
        self.greeting_label.pack(pady=(0, 2), padx=10)

        # Textbox for name change
        self.name_entry = tk.Entry(
            self.main_frame,
            bg="#1a1a1a",
            fg=color_text,
            insertbackground=color_text,
            border=1,
            relief="flat",
            highlightcolor=color_main,
            highlightthickness=1,
            justify='center'
        )
        self.name_entry.insert(0, "Type Name & Enter")
        self.name_entry.pack(pady=5, padx=10)
        self.name_entry.bind("<Return>", self.save_name)

        # Stats Container (to allow hiding/showing later if needed)
        self.stats_container = tk.Frame(self.main_frame, bg="black")
        self.stats_container.pack(fill="both", expand=True)

        self.fps_label = tk.Label(self.stats_container, text="FPS: 0", fg=color_text, bg="black", font=self.stats_font)
        self.cps_label = tk.Label(self.stats_container, text="CPS: 0", fg=color_text, bg="black", font=self.stats_font)
        self.cpu_label = tk.Label(self.stats_container, text="CPU: 0%", fg="#ffac81", bg="black",
                                  font=("Segoe UI", 9, "bold"))
        self.ram_label = tk.Label(self.stats_container, text="RAM: 0.0GB", fg="#ffac81", bg="black",
                                  font=("Segoe UI", 9, "bold"))

        for lbl in [self.fps_label, self.cps_label, self.cpu_label, self.ram_label]:
            lbl.pack(anchor="w", padx=10, pady=1)

        # --- Bind Dragging to multiple elements ---
        for widget in [self.main_frame, self.top_bar, self.greeting_label, self.stats_container,
                       self.fps_label, self.cps_label, self.cpu_label, self.ram_label]:
            widget.bind("<Button-1>", self.start_drag)
            widget.bind("<B1-Motion>", self.do_drag)

    # --- Close Logic ---
    def quit_app(self):
        self.listener.stop()  # Stop the mouse listener thread
        self.root.destroy()

    # --- Dragging Logic ---
    def start_drag(self, event):
        self._offset_x = event.x
        self._offset_y = event.y

    def do_drag(self, event):
        x = self.root.winfo_x() + event.x - self._offset_x
        y = self.root.winfo_y() + event.y - self._offset_y
        self.root.geometry(f"+{x}+{y}")

    # --- Other Logic ---
    def save_name(self, event):
        new_name = self.name_entry.get()
        if new_name and new_name != "Type Name & Enter":
            self.greeting_var.set(f"Hello {new_name}!")
        self.name_entry.pack_forget()
        self.root.focus_set()

    def on_click(self, x, y, button, pressed):
        if pressed:
            self.click_times.append(time.time())

    def update_loop(self):
        try:
            now = time.time()
            while self.click_times and self.click_times[0] < now - 1.0:
                self.click_times.popleft()
            self.cps_label.config(text=f"CPS: {len(self.click_times)}")

            dt = now - self.last_time
            self.last_time = now
            if dt > 0:
                self.fps_label.config(text=f"FPS: {int(1.0 / dt)}")

            cpu_usage = psutil.cpu_percent(interval=None)
            ram_used_gb = psutil.virtual_memory().used / (1024 ** 3)
            self.cpu_label.config(text=f"SYS CPU: {cpu_usage}%")
            self.ram_label.config(text=f"SYS RAM: {ram_used_gb:.1f}GB")

            self.root.after(16, self.update_loop)
        except:
            pass  # Prevents errors if closing while updating


if __name__ == "__main__":
    ColGMDInterigation()