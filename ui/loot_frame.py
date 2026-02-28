# ui/loot_frame.py
import tkinter as tk
from tkinter import ttk
import re

class LootFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#1a1a1a")

        # ================= SCROLLABLE CONTAINER =================

        self.canvas = tk.Canvas(self, bg="#1a1a1a", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#1a1a1a")

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )

        # Update scroll region when frame changes
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        # Force scrollable_frame width to match canvas width
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(
                self.canvas_window,
                width=e.width
            )
        )

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # ================= UI CONTENT =================

        tk.Label(
            self.scrollable_frame,
            text="LOOT SPLIT CALCULATOR",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))

        # ================= INPUT FIELDS =================

        input_frame = tk.Frame(self.scrollable_frame, bg="#1a1a1a")
        input_frame.pack(anchor="w", padx=15, pady=10, fill="x")

        # Total Loot
        tk.Label(
            input_frame,
            text="Total Loot:",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 11)
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.total_loot_var = tk.StringVar(value="0")
        self.total_loot_entry = tk.Entry(
            input_frame,
            textvariable=self.total_loot_var,
            bg="#333333",
            fg="white",
            width=20
        )
        self.total_loot_entry.grid(row=0, column=1, sticky="w", padx=(10, 0))
        self.total_loot_entry.bind('<FocusOut>', lambda e: self._format_number_var(self.total_loot_var))
        self.total_loot_entry.bind('<FocusIn>', lambda e: self._unformat_number_var(self.total_loot_var))

        # Repair Cost
        tk.Label(
            input_frame,
            text="Repair Cost:",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 11)
        ).grid(row=1, column=0, sticky="w", pady=5)

        self.repair_cost_var = tk.StringVar(value="0")
        self.repair_cost_entry = tk.Entry(
            input_frame,
            textvariable=self.repair_cost_var,
            bg="#333333",
            fg="white",
            width=20
        )
        self.repair_cost_entry.grid(row=1, column=1, sticky="w", padx=(10, 0))
        self.repair_cost_entry.bind('<FocusOut>', lambda e: self._format_number_var(self.repair_cost_var))
        self.repair_cost_entry.bind('<FocusIn>', lambda e: self._unformat_number_var(self.repair_cost_var))

        # Number of Players
        tk.Label(
            input_frame,
            text="Number of Players:",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 11)
        ).grid(row=2, column=0, sticky="w", pady=5)

        self.player_count_var = tk.StringVar(value="0")
        self.player_count_entry = tk.Entry(
            input_frame,
            textvariable=self.player_count_var,
            bg="#333333",
            fg="white",
            width=20
        )
        self.player_count_entry.grid(row=2, column=1, sticky="w", padx=(10, 0))

        # Guild Cut Percentage (default 20%)
        tk.Label(
            input_frame,
            text="Guild Cut (%):",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 11)
        ).grid(row=3, column=0, sticky="w", pady=5)

        self.guild_cut_var = tk.StringVar(value="20")
        self.guild_cut_entry = tk.Entry(
            input_frame,
            textvariable=self.guild_cut_var,
            bg="#333333",
            fg="white",
            width=20
        )
        self.guild_cut_entry.grid(row=3, column=1, sticky="w", padx=(10, 0))

        # Player List (for names)
        tk.Label(
            self.scrollable_frame,
            text="Player Names (one per line):",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))

        self.player_list_box = tk.Text(
            self.scrollable_frame,
            height=12,
            bg="#333333",
            fg="white",
            insertbackground="white"
        )
        self.player_list_box.pack(fill="x", padx=15, pady=5)

        # Calculate Button
        self.calc_btn = tk.Button(
            self.scrollable_frame,
            text="Calculate Loot Split",
            bg="#333333",
            fg="#d4af37",
            activebackground="#444444",
            command=self.calculate_split
        )
        self.calc_btn.pack(pady=15)

        # ================= BOT COMMAND SETTINGS =================

        settings_frame = tk.Frame(self.scrollable_frame, bg="#1a1a1a")
        settings_frame.pack(anchor="w", padx=15, pady=10)

        tk.Label(
            settings_frame,
            text="Bot Balance Command Prefix:",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 10)
        ).pack(side="left", padx=(0, 5))

        self.bot_command_var = tk.StringVar(value="/balance add")
        self.bot_command_entry = tk.Entry(
            settings_frame,
            textvariable=self.bot_command_var,
            bg="#333333",
            fg="white",
            width=20
        )
        self.bot_command_entry.pack(side="left")

        # ================= BREAKDOWN DISPLAY =================

        tk.Label(
            self.scrollable_frame,
            text="Calculation Breakdown:",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))

        self.breakdown_box = tk.Text(
            self.scrollable_frame,
            height=8,
            bg="#333333",
            fg="#00ff00",
            insertbackground="white"
        )
        self.breakdown_box.pack(fill="x", padx=15, pady=5)

        # ================= OUTPUT =================

        tk.Label(
            self.scrollable_frame,
            text="Commands Output:",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))

        self.output_box = tk.Text(
            self.scrollable_frame,
            height=8,
            bg="#333333",
            fg="white",
            insertbackground="white"
        )
        self.output_box.pack(fill="x", padx=15, pady=5)

        # Copy Button
        self.copy_btn = tk.Button(
            self.scrollable_frame,
            text="Copy Commands to Clipboard",
            bg="#333333",
            fg="#d4af37",
            activebackground="#444444",
            command=self.copy_to_clipboard
        )
        self.copy_btn.pack(pady=10)

    # ----------------------------------
    # helper utilities
    # ----------------------------------
    def _format_number_var(self, var):
        """Insert commas into the StringVar value."""
        v = var.get().replace(",", "")
        if v.isdigit():
            var.set(f"{int(v):,}")

    def _unformat_number_var(self, var):
        """Remove commas so editing works naturally."""
        var.set(var.get().replace(",", ""))

    def calculate_split(self):
        """Calculate loot split and generate commands"""
        self.breakdown_box.delete("1.0", tk.END)
        self.output_box.delete("1.0", tk.END)

        try:
            total_loot = int(self.total_loot_var.get().replace(",", "") or 0)
            repair_cost = int(self.repair_cost_var.get().replace(",", "") or 0)
            player_count = int(self.player_count_var.get())
            guild_cut_percent = int(self.guild_cut_var.get())

            if total_loot <= 0 or player_count <= 0:
                self.breakdown_box.insert(tk.END, "ERROR: Loot and player count must be > 0\n")
                return

            # Calculations
            loot_after_repair = total_loot - repair_cost
            guild_cut_amount = int(loot_after_repair * (guild_cut_percent / 100))
            player_pool = loot_after_repair - guild_cut_amount
            per_player = player_pool // player_count  # Integer division for whole silver
            remainder = player_pool % player_count  # leftover remains with guild

            # Display breakdown
            breakdown = (
                f"Total Loot: {total_loot:,}\n"
                f"Repair Cost: {repair_cost:,}\n"
                f"Loot After Repair: {loot_after_repair:,}\n"
                f"Loot After Repair and Cut ({guild_cut_percent}%): {player_pool:,}\n"
                f"\n"
                f"Guild Cut ({guild_cut_percent}%): {guild_cut_amount:,}\n"
                f"Player Pool ({100-guild_cut_percent}%): {player_pool:,}\n"
                f"Per Player: {per_player:,}\n"
            )
            if remainder > 0:
                breakdown += f"Remainder (kept by guild): {remainder:,} silver\n"

            self.breakdown_box.insert(tk.END, breakdown)

            # Get and parse player names (only include lines with '@')
            # and ignore any text after a space following the name.
            raw_lines = self.player_list_box.get("1.0", tk.END).splitlines()
            players = []
            for ln in raw_lines:
                s = ln.strip()
                if not s:
                    continue
                # strip leading indices like [2]
                s = re.sub(r'^\s*\[\d+\]\s*', '', s)
                # only consider lines that contain an @ mention
                if '@' not in s:
                    continue
                after = s.split('@', 1)[1].strip()
                # take first word after @, ignoring any trailing numbers or text
                name = after.split()[0] if after else ''
                if name:
                    players.append(name)

            if len(players) != player_count:
                self.output_box.insert(
                    tk.END,
                    f"WARNING: Expected {player_count} players, got {len(players)}\n\n"
                )

            # Generate commands
            bot_cmd = self.bot_command_var.get().strip()
            self.output_box.insert(tk.END, "=== COPY & PASTE TO DISCORD ===\n\n")

            total_distributed = 0
            for player in players:
                amount = per_player
                total_distributed += amount
                self.output_box.insert(
                    tk.END,
                    f"{bot_cmd} @{player} {amount}\n"
                )

            self.output_box.insert(tk.END, "\n" + "="*32 + "\n")
            self.output_box.insert(
                tk.END,
                f"TOTAL DISTRIBUTED: {total_distributed:,}\n"
            )
            self.output_box.insert(
                tk.END,
                f"GUILD CUT: {guild_cut_amount:,}\n"
            )

        except ValueError:
            self.breakdown_box.insert(tk.END, "ERROR: Invalid input. Use numbers only.\n")

    def copy_to_clipboard(self):
        """Copy commands to clipboard"""
        content = self.output_box.get("1.0", tk.END).strip()
        if not content:
            return

        root = self.winfo_toplevel()
        root.clipboard_clear()
        root.clipboard_append(content)
        root.update()