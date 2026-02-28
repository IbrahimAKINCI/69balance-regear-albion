# SIXTYNINE Officer Tool

> A powerful **Python GUI tool** for guild officers to quickly calculate loot splits and manage regear payouts in **Albion Online**.  
> Built with **Tkinter** and **Pillow**, it generates Discord-ready commands to save time and avoid manual calculations.  

---

## 🌟 Features

### 💰 Loot Split Calculator
- Automatically calculate loot distribution per player with the formula:  


- No more manual math — just input loot and number of players.

### ⚔️ Regear Management
- Track who died during fights and calculate their regear cost per item.  
- Supports multiple items and tiers with predefined prices (`data/regear_prices.py`).  
- Generates ready-to-use Discord commands like:  

### 🎨 Fancy UI
- Guild-themed colors and logo.  
- Scrollable tables for regear lists.  
- Interactive checkboxes to select players who died.

### 📋 Export / Copy Commands
- Copy the generated commands directly from the output box for Discord.  

---

## 🛠 Installation & Building the EXE

1. **Make EXE:**

Create a virtual environment (recommended):
    python -m venv venv
Activate your environment:
    venv\Scripts\activate
Install dependencies:
    pip install -r requirements.txt

## Build the EXE (Windows only):
    pyinstaller --onefile --windowed --name "SIXTYNINE OFFICER TOOL" \
    --icon=assets/sixtynineFlag.ico \
    --add-data "assets/sixtynineFlag.png;assets" \
    --hidden-import PIL main.py

## Run the EXE:
    dist/SIXTYNINE OFFICER TOOL.exe



⚠️ **License / Copyright**
```text
© 2026 SIXTYNINE Guild. All rights reserved.
This software is for use only by members of the SIXTYNINE guild.
No redistribution or commercial use allowed.

a