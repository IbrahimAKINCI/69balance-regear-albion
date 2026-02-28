# ui/main_window.py
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk  # For logo

from ui.loot_frame import LootFrame
from ui.regear_frame import RegearFrame

class GuildApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SIXTYNINE Officer Tool")
        self.root.geometry("1000x700")
        self.root.configure(bg="#1a1a1a")
        self.root.resizable(False, False)

        # Header with logo and title
        self.header_frame = tk.Frame(self.root, bg="#1a1a1a")
        self.header_frame.pack(pady=10)

        # Load logo
        try:
            logo_image = Image.open("assets/sixtynineFlag.png")
            logo_image = logo_image.resize((100, 100), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(logo_image)
            logo_label = tk.Label(self.header_frame, image=self.logo_photo, bg="#1a1a1a")
            logo_label.pack(side="left", padx=10)
        except Exception as e:
            print("Logo not found:", e)

        title_label = tk.Label(
            self.header_frame,
            text="GUILD OFFICER TOOL",
            font=("Arial", 24, "bold"),
            bg="#1a1a1a",
            fg="#d4af37"
        )
        title_label.pack(side="left", padx=10)

        # Navigation buttons
        self.nav_frame = tk.Frame(self.root, bg="#1a1a1a")
        self.nav_frame.pack(pady=10)

        self.loot_btn = tk.Button(
            self.nav_frame,
            text="Loot Split",
            font=("Arial", 14),
            bg="#333333",
            fg="#d4af37",
            width=15,
            command=self.show_loot
        )
        self.loot_btn.pack(side="left", padx=10)

        self.regear_btn = tk.Button(
            self.nav_frame,
            text="Regear",
            font=("Arial", 14),
            bg="#333333",
            fg="#d4af37",
            width=15,
            command=self.show_regear
        )
        self.regear_btn.pack(side="left", padx=10)

        # Dynamic content frame
        self.content_frame = tk.Frame(self.root, bg="#1a1a1a")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Initialize frames (but do not pack yet)
        self.loot_frame = LootFrame(self.content_frame)
        self.regear_frame = RegearFrame(self.content_frame)

        # Show Loot frame by default
        self.show_loot()

    def show_loot(self):
        self.regear_frame.pack_forget()
        self.loot_frame.pack(fill="both", expand=True)

    def show_regear(self):
        self.loot_frame.pack_forget()
        self.regear_frame.pack(fill="both", expand=True)

    def run(self):
        self.root.mainloop()