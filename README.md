# RGB Matrix Advent Calendar - Featherwing Edition

🎄 **Auto-rotating programs for Featherwing RGB Matrix displays** (no buttons required)

## About This Repository

This is the **Featherwing-optimized version** of the RGB Matrix Advent Calendar. It's designed for displays that **don't have button hardware**, with fully automatic program rotation every 20 seconds.

> **For the original version with button support**, see the main repository:  
> [`RGB-Matrix-julkalender`](https://github.com/axelmagnus/RGB-Matrix-julkalender)

## Features

### 🎨 5 Auto-Rotating Programs (20 seconds each)

1. **🎄 Advent Calendar** - Countdown to Christmas with animated snow
2. **🔬 Game of Life** - Conway's cellular automaton simulation
3. **🌈 Rainbow** - Full-screen color animation
4. **💧 Ripples** - Water ripple effect
5. **🎯 Collision** - Particle collision physics

### ✨ Special Features

- ✅ **No buttons required** - Fully automatic rotation
- ✅ **Calendar icon animation** - Fades to new icon every time you return to calendar
- ✅ **Smooth transitions** - Palette-based fade effects
- ✅ **Easy configuration** - Just edit two values to customize timing
- ✅ **Optional serial control** - Can still control via USB serial if needed

## Quick Start

### 1. Installation

```bash
git clone https://github.com/axelmagnus/RGB-Matrix-julkalender-FW.git
cd RGB-Matrix-julkalender-FW
cp code.py /Volumes/CIRCUITPY/
```

### 2. Configuration

Edit `/Volumes/CIRCUITPY/settings.toml`:
```
TIMEZONE = "Europe/Stockholm"
CIRCUITPY_WIFI_SSID = "your_wifi"
CIRCUITPY_WIFI_PASSWORD = "your_password"
```

### 3. Power On

Plug in the display - it starts automatically!

## Customization

**Edit `code.py` to change:**

```python
PROGRAM_DURATION = 20.0        # Duration per program (seconds)
ICON_CYCLE_INTERVAL = 10.0     # Icon change interval in calendar (seconds)
```

## Hardware Requirements

- **Display:** Adafruit RGB Matrix 64×32
- **Controller:** Matrix Portal M4, Feather ESP32-S2, or compatible
- **Buttons:** ❌ **NOT needed** (this is the advantage!)
- **Power:** USB or battery

## Documentation

- 📖 **[QUICK_START.md](QUICK_START.md)** - Easy setup guide (start here!)
- 📖 **[README_FEATHERWING.md](README_FEATHERWING.md)** - Complete feature guide
- 📖 **[COMPLETION_REPORT.md](COMPLETION_REPORT.md)** - Technical details
- 📖 **[CHANGES.md](CHANGES.md)** - What was modified

## Differences from Original

| Feature | Original | Featherwing FW |
|---------|----------|-----------------|
| Buttons | ✅ Required | ❌ Not needed |
| Duration | 30 seconds | 20 seconds |
| Control | Manual buttons | Automatic |
| Icon Change | Manual/Timer | Auto on return |
| Repository | `RGB-Matrix-julkalender` | `RGB-Matrix-julkalender-FW` |

## Programs in Detail

### Advent Calendar 🎄
- Countdown timer to December 24
- Animated falling snow particles
- 16 different Xmas icons that fade in/out every 10 seconds
- Rainbow-pulsing text color
- NTP time sync via Wi-Fi

### Game of Life 🔬
- Conway's Game of Life
- Starts with text seeds: "PAULI TEKNIK" + "GAME OF LIFE"
- 100 random seed cells
- Rainbow colors based on cell age

### Rainbow 🌈
- Full-screen colorful animation
- Smooth color transitions
- CPU-efficient rotation effect

### Ripples 💧
- Water ripple physics simulation
- Interactive wave patterns
- Beautiful liquid motion

### Collision 🎯
- Particle collision physics
- Momentum-based movement
- Dynamic color effects

## Serial Console Control (Optional)

Connect via USB serial (115200 baud) to send commands:

```bash
# Select calendar icon (0-15)
minicom -D /dev/ttyUSB0
> 5         # Icon #5

# Advance to next icon
> n

# Reload code
Ctrl+D
```

## Power Considerations

- **Low power mode:** Other programs run at 0.3 brightness to save power
- **Display brightness:** Calendar at full brightness, games dimmer
- **CPU:** Always running, consider USB power for 24/7 operation

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Programs not rotating | Restart device (Ctrl+D in serial) |
| Icon not changing | Check `xmasicons256.png` exists |
| Wrong time | Update TIMEZONE in settings.toml |
| No display | Check USB power and matrix connections |

## Files Included

```
code.py                   - Main application (no buttons)
xmasicons256.png         - Calendar icon sheet (16 icons)
xmasicons.png            - Additional icon sprites
settings.toml            - Configuration file
lib/                     - CircuitPython libraries
README_FEATHERWING.md    - Complete guide
QUICK_START.md          - Setup instructions
COMPLETION_REPORT.md     - Technical report
CHANGES.md              - Modification details
```

## References

- [CircuitPython Documentation](https://docs.circuitpython.org/)
- [Adafruit Matrix Portal](https://www.adafruit.com/product/4745)
- [DisplayIO Guide](https://docs.circuitpython.org/en/latest/shared_bindings/displayio/index.html)

## Repository Information

- **Language:** CircuitPython
- **Hardware:** Adafruit Matrix Portal / Feather
- **Display:** 64×32 RGB Matrix
- **Last Updated:** December 2024
- **Status:** ✅ Ready to use

## License

See original repository for license information.

## Related

- **Original Repository:** [RGB-Matrix-julkalender](https://github.com/axelmagnus/RGB-Matrix-julkalender) - Version with button support
- **Author:** [axelmagnus](https://github.com/axelmagnus)

---

**Made with ❤️ for Featherwing displays**

✨ No buttons, just pure holiday magic! 🎄

