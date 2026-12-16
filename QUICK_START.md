# Quick Start - Featherwing RGB Matrix Calendar

## What Changed

✅ **Buttons removed** - No more button code
✅ **Auto-rotation added** - Programs switch every 20 seconds  
✅ **Icon animation** - Calendar icon changes each time you return

## Programs (Auto-Rotating)

```
20 sec  → 20 sec  → 20 sec  → 20 sec  → 20 sec  → 20 sec  → ...
 🎄     →  🔬    →  🌈    →  💧    →  🎯    →  🎄   
Calendar  Life    Rainbow  Ripples Collision Calendar
```

## Setup

1. **Copy to device:**
   ```bash
   cp code.py /Volumes/CIRCUITPY/
   ```

2. **Keep these files on device:**
   - `xmasicons256.png` - Calendar icons
   - `settings.toml` - Configuration
   - `lib/` - All libraries

3. **Power on** - Display starts automatically

## Configuration

**Change duration in `code.py`:**
```python
PROGRAM_DURATION = 20.0        # seconds per program
ICON_CYCLE_INTERVAL = 10.0     # seconds between calendar icon changes
```

## Serial Console (Optional)

Connect via USB serial at 115200 baud:

```
Send:  "5"      → Selects icon #5
Send:  "n"      → Next icon  
Send:  Ctrl+D   → Reload code
```

## Calendar Features

- **Countdown:** Days until Dec 24
- **Snow:** Animated falling snow particles
- **Icons:** 16 different Xmas icons, fade in/out every 10 seconds
- **Colors:** Rainbow pulsing text color

## Other Programs

| Program | Description |
|---------|-------------|
| Game of Life | Conway's cellular automaton with seeds |
| Rainbow | Full-screen color animation |
| Ripples | Water ripple effect |
| Collision | Particle collision physics |

## Troubleshooting

| Problem | Solution |
|---------|----------|
| No display | Check USB power and matrix connections |
| Programs not rotating | Restart device (Ctrl+D in serial) |
| Icon not changing | Ensure `xmasicons256.png` exists |
| Wrong timezone | Edit `settings.toml` TIMEZONE value |

## Hardware

**Required:**
- Featherwing RGB Matrix display (64×32)
- CircuitPython board (Matrix Portal M4, Feather ESP32-S2, etc.)
- USB power

**NOT required:**
- Buttons (code doesn't use them)
- Rotary encoder
- Any input hardware

## Files

| File | Purpose |
|------|---------|
| `code.py` | Main application |
| `xmasicons256.png` | 16 calendar icons |
| `lib/` | CircuitPython libraries |
| `settings.toml` | Wi-Fi and timezone config |

## Tips

- **Automatic NTP sync** - Device syncs time from internet on startup
- **Low power mode** - Brightness drops to 0.3 for non-calendar programs
- **Easy modification** - Change `PROGRAM_DURATION` for different rotation speeds
- **No maintenance** - Just plug in and it runs forever

---

**Made for:** Featherwing RGB Matrix calendar displays  
**Tested with:** Adafruit Matrix Portal M4  
**Last updated:** December 2024
