# ui/regear_frame.py
import tkinter as tk
from tkinter import ttk
import re

from data.regear_prices import REGEAR_PRICES

# Example hardcoded regear prices


class RegearFrame(tk.Frame):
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

        # Paste Label
        tk.Label(
            self.scrollable_frame,
            text="Paste fight list here (include T8 or T9 if you need that tier):",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 0))

        # Text Box
        self.text_box = tk.Text(
            self.scrollable_frame,
            height=8,
            bg="#333333",
            fg="white",
            insertbackground="white"
        )
        self.text_box.pack(fill="x", padx=15, pady=5)

        # Load Button
        self.load_btn = tk.Button(
            self.scrollable_frame,
            text="Load Players",
            bg="#333333",
            fg="#d4af37",
            activebackground="#444444",
            command=self.load_players
        )
        self.load_btn.pack(pady=10)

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
        
        tk.Label(
            settings_frame,
            text="(e.g., /balance add, !addsilver, /give-silver)",
            fg="#999999",
            bg="#1a1a1a",
            font=("Arial", 9)
        ).pack(side="left", padx=(5, 0))

        # debug_label was previously used during development; it's no longer needed
        # (kept in code for possible future diagnostics but not shown)
        # self.debug_label = tk.Label(
        #     self.scrollable_frame,
        #     text="",
        #     fg="#ff6b6b",
        #     bg="#1a1a1a",
        #     font=("Arial", 10)
        # )
        # self.debug_label.pack(anchor="w", padx=15, pady=5)

        # ================= TABLE =================

        columns = ("Died", "Player", "Item", "Tier", "Price")

        self.tree = ttk.Treeview(
            self.scrollable_frame,
            columns=columns,
            show="headings",
            height=15
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")

        # define a tag for rows where the price could not be determined
        self.tree.tag_configure("missing", foreground="red")

        self.tree.pack(fill="both", expand=True, padx=15, pady=10)

        self.tree.bind("<Button-1>", self.toggle_checkbox)
        # allow double-click on tier cell to flip between T8 / T9 and recalc price
        self.tree.bind("<Double-1>", self.on_double_click)

        # Store checkbox states
        self.checkbox_states = {}

        # pre-compute a lowercase->canonical key map for price lookups
        self.regear_lower_map = {k.lower(): k for k in REGEAR_PRICES.keys()}

        # ================= GENERATE BUTTON =================

        self.generate_btn = tk.Button(
            self.scrollable_frame,
            text="Generate Regear Commands",
            bg="#333333",
            fg="#d4af37",
            activebackground="#444444",
            command=self.generate_commands
        )
        self.generate_btn.pack(pady=15)

        # Copy Button
        self.copy_btn = tk.Button(
            self.scrollable_frame,
            text="Copy Commands to Clipboard",
            bg="#333333",
            fg="#d4af37",
            activebackground="#444444",
            command=self.copy_to_clipboard
        )
        self.copy_btn.pack(pady=5)

        # ================= OUTPUT =================

        tk.Label(
            self.scrollable_frame,
            text="Commands Output:",
            fg="#d4af37",
            bg="#1a1a1a",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=15)

        self.output_box = tk.Text(
            self.scrollable_frame,
            height=8,
            bg="#333333",
            fg="white",
            insertbackground="white"
        )
        self.output_box.pack(fill="x", padx=15, pady=10)

    # ================= LOGIC =================

    def load_players(self):
        self.tree.delete(*self.tree.get_children())
        self.checkbox_states = {}

        # During development we printed keys to console; no longer necessary.
        # all_keys = list(self.regear_lower_map.keys())
        # debug_msg = f"Available items: {len(all_keys)} keys"
        # self.debug_label.config(text=debug_msg)
        # print(f"DEBUG: All available item keys: {all_keys}")

        # Get all lines from text box
        text = self.text_box.get("1.0", tk.END).strip().split("\n")


        for line in text:
            line = line.strip()
            if not line:
                continue

            # Expecting format: Item [T8|T9] @ Player
            if "@" in line:
                item_part, player_part = line.split("@", 1)
                item_input = item_part.strip()      # remove extra spaces
                player = player_part.strip()        # remove extra spaces

                # ----- determine tier from the item text -----
                tier = "T9"  # default tier if nothing specified
                # look for a standalone T8 or T9 (case‑insensitive)
                # e.g. "caller T8" or "T8 caller" or "caller t9"
                import re
                m = re.search(r"\bT([89])\b", item_input, flags=re.IGNORECASE)
                if m:
                    tier = "T" + m.group(1).upper()
                    # remove the tier token from the item name so we can match
                    # strip common surrounding punctuation like parentheses or brackets too
                    item_input = re.sub(r"[\(\[]?\bT[89]\b[\)\]]?", "", item_input, flags=re.IGNORECASE).strip()
                
                # Remove leading [N] prefixes like [4], [5] that come from pasting
                item_input = re.sub(r"^\s*\[\d+\]\s*", "", item_input).strip()

                # ----------------- lookup price -----------------
                # Normalize input for case-insensitive match
                item_key = self.regear_lower_map.get(item_input.lower(), None)

                if item_key:
                    # if the tier exists for that item use it, otherwise fallback to 0
                    price = REGEAR_PRICES[item_key].get(tier, 0)
                else:
                    price = 0
                # format string for display (commas) so users can read large numbers
                price_str = f"{price:,}"
                
                # lookup info used to be printed for debugging; omitted now
                # print(f"DEBUG: item_input='{item_input}' tier={tier} | matched_key='{item_key}' | price={price}")
                # If we couldn't resolve the item, keep the original input so user sees
                # what was pasted and can correct it if necessary.

                # Insert row into tree
                # apply a tag if the lookup failed (price is zero)
                tags = ()
                if price == 0:
                    tags = ("missing",)

                iid = self.tree.insert(
                    "",
                    "end",
                    values=("☐", player, item_input, tier, price_str),
                    tags=tags
                )

                # Initialize checkbox state
                self.checkbox_states[iid] = False

    def toggle_checkbox(self, event):
        region = self.tree.identify("region", event.x, event.y)

        if region == "cell":
            row = self.tree.identify_row(event.y)
            col = self.tree.identify_column(event.x)

            if col == "#1":
                current = self.checkbox_states.get(row, False)
                new_val = not current
                self.checkbox_states[row] = new_val

                self.tree.set(row, "Died", "☑" if new_val else "☐")

    def on_double_click(self, event):
        """Double‑clicking the Tier column toggles between T8 and T9 and updates price."""
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        row = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)
        if col == "#4":  # Tier column index
            current_tier = self.tree.set(row, "Tier")
            new_tier = "T8" if current_tier == "T9" else "T9"
            self.tree.set(row, "Tier", new_tier)

            # recalc price based on the new tier
            item = self.tree.set(row, "Item")
            key = self.regear_lower_map.get(item.lower())
            price = 0
            if key:
                price = REGEAR_PRICES[key].get(new_tier, 0)

            self.tree.set(row, "Price", f"{price:,}")
            # adjust missing tag if needed
            if price == 0:
                self.tree.item(row, tags=("missing",))
            else:
                self.tree.item(row, tags=())

    def generate_commands(self):
        self.output_box.delete("1.0", tk.END)

        total_payout = 0
        bot_cmd = self.bot_command_var.get().strip()
        
        # Collect all checked items
        commands = []

        for iid, checked in self.checkbox_states.items():
            if checked:
                player = self.tree.set(iid, "Player")
                # remove commas before converting back to int
                price_text = self.tree.set(iid, "Price").replace(",", "")
                try:
                    price = int(price_text)
                except ValueError:
                    price = 0

                total_payout += price
                commands.append(f"{bot_cmd} @{player} {price}")

        if not commands:
            self.output_box.insert(tk.END, "No players selected!\n")
            return

        # Output formatted commands
        self.output_box.insert(tk.END, "=== COPY & PASTE TO DISCORD ===")
        self.output_box.insert(tk.END, "\n\n")
        
        for cmd in commands:
            self.output_box.insert(tk.END, f"{cmd}\n")

        self.output_box.insert(tk.END, "\n" + "="*32 + "\n")
        self.output_box.insert(
            tk.END,
            f"TOTAL REGEAR: {total_payout:,} silver\n"
        )
        self.output_box.insert(
            tk.END,
            f"Players: {len(commands)}\n"
        )

    def copy_to_clipboard(self):
        """Copy all commands from output_box to clipboard"""
        content = self.output_box.get("1.0", tk.END).strip()
        if not content or content == "No players selected!":
            return
        
        # Copy to clipboard
        self.root = self.winfo_toplevel()
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.root.update()