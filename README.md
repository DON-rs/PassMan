blah blah blah

# Self-Note: Found a (potential) issue for Linux users, don't follow this if the app opens properly

On Linux Mint, I ran the executable through the terminal and saw this:
```bash
qt.qpa.plugin: From 6.5.0, xcb-cursor0 or libxcb-cursor0 is needed to load the Qt xcb platform plugin.
qt.qpa.plugin: Could not load the Qt platform plugin "xcb" in "" even though it was found.
This application failed to start because no Qt platform plugin could be initialized. Reinstalling the application may fix this problem.

Available platform plugins are: xcb, wayland-brcm, wayland-egl, wayland, minimalegl, vkkhrdisplay, vnc, offscreen, minimal, eglfs, linuxfb.
```
**Solution (command suggested by DeepSeek)**

Key package (from the error log):
```bash
sudo apt install libxcb-cursor0
```
Some additional packages (add them just in case):
```bash
sudo apt install libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-xfixes0 libxcb-xinerama0 libxkbcommon-x11-0
```

-----

# Issue Kanban:

## Fixed:
- It never ends 😭

## Needs change:
- Add PyInstaller `.zip` to Releases
- 📌 (Arch Linux / QT-based DEs): **QFileDialog is still not native (Dolphin dialog), but as a compromise I have applied manual styling to make the text more readable.**

## Found:
- (Linux Mint / GTK-based DEs): The main editor window does not show up maximised, even though `showMaximized()` is used
  - I probably scaled it wrong in Qt Creator, will set it up on Mint later to fix

- (Adding / Editing Entries) - notes field should be optional
  - Even better, just have one Description field for all the metadata
    - **Username** | **Password** | **Description**
  - Users would likely not even use (or want) these separate fields anyway

- Fallback Status ENABLED message not updated when fallback toggle is triggered
