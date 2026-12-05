# 🟠 Desktop Stickman — Interactive Desktop Companion & Minecraft Builder

Inspired by *Animator vs. Animation* and *Minecraft*, **Desktop Stickman** is a lightweight, transparent overlay game written in **100% pure Python**. Your stickman lives right on your Windows desktop, climbs onto open application windows, builds structures with Minecraft blocks, and can even grab and throw your mouse cursor!

> 💡 **Zero Dependencies:** No external libraries (`pip install`) required. Built entirely with Python's built-in standard libraries (`tkinter` and `ctypes`).

---

## ✨ Features

* **🖥️ Smart Window & Desktop Detection (Z-Order):** Automatically scans open windows from front to back. The stickman lands only on visible top edges of windows and desktop icons, ignoring obscured areas behind active windows.
* **🧱 Minecraft Building & Functional Blocks:**
  * **2-Block Tall Doors:** Click to open and close; walk right through them when open.
  * **Ladders:** Climb up and down smoothly using `W` and `S`.
  * **Slime Blocks & Beds:** Act as bouncy trampolines that launch you high into the air.
  * **TNT:** Punch to detonate, clearing a 5x5 block radius and scattering nearby desktop icons.
  * **28 Total Blocks:** Oak, spruce, birch, stone bricks, glass, glowstone, obsidian, bookshelves, chest, and more.
* **🖱️ Cursor Grab & Throw:** Press `F` when near the mouse cursor to catch it with both hands, drag it around as you run, and press `F` or `Left Click` to launch it across the screen.
* **🖵 Multi-Monitor & High-DPI Support:** Automatically spawns on your secondary monitor if connected (or falls back to your primary display) with crisp, native resolution scaling.
* **💥 Destructible Desktop Icons:** Punch desktop shortcuts or blow them up with TNT, then restore every icon to its exact original position with a single key.

---

## 🎮 Controls

| Key / Action | Description |
| :--- | :--- |
| **`A` / `D`** or **`Left` / `Right Arrow`** | Walk left and right |
| **`W` / `Space`** or **`Up Arrow`** | Jump and climb up ladders |
| **`S`** or **`Down Arrow`** | Climb down ladders and drop through window edges |
| **`1`** | Select the fixed empty hand slot (punching) |
| **`2` - `3` - `4`** | Select building block slots on your hotbar |
| **`E`** | Open / close the 28-block Minecraft inventory |
| **`Left Click`** | Place selected block on empty space; interact with or break existing blocks/icons |
| **`Right Click`** | Break blocks and desktop icons |
| **`F`** | Grab nearby mouse cursor; press again (or `Left Click`) to throw it |
| **`C`** | Clear all placed blocks from the screen |
| **`R`** | Restore all broken desktop icons to their original positions |
| **`ESC`** | Restore all icons and safely exit the program |

---

## 🚀 Installation & Usage

1. Make sure you have **Python 3** installed on Windows.
2. Download **`stickman.pyw`** from this repository.
3. Double-click **`stickman.pyw`** to launch it silently without a console window.
   * *Alternatively, run via terminal:* `python stickman.pyw`

---

## 🛡️ Safety Note

Breaking or blowing up desktop icons **does not delete** any files or shortcuts on your computer. Icons are temporarily moved off-screen and are automatically restored to their exact original coordinates whenever you press **`R`** or exit with **`ESC`**.
