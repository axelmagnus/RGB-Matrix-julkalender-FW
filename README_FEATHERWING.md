# RGB Matrix Featherwing Calendar - No Buttons Edition

This is the button-free version of the RGB Matrix calendar, optimized for Featherwing displays without button hardware.

## Features

### Automatic Program Rotation
The display automatically cycles through 5 different programs, each showing for **20 seconds**:

1. **Advent Calendar** 🎄
   - Countdown to Christmas (Dec 24)
   - Animated falling snow
   - Random Xmas icons that fade in and out
   - Icon changes every time the calendar returns

2. **Game of Life** 🔬
   - Conway's Game of Life simulation
   - Started with text seeds: "PAULI TEKNIK" and "GAME OF LIFE"
   - Rainbow colors based on cell age

3. **Rainbow** 🌈
   - Full-screen rainbow animation
   - Rotating color wheel

4. **Ripples** 💧
   - Water ripple effect simulation
   - Interactive visual patterns

5. **Collision** 🎯
   - Particle collision simulation

## Configuration

Edit these values in `code.py` to customize:

```python
PROGRAM_DURATION = 20.0        # Seconds per program
ICON_CYCLE_INTERVAL = 10.0     # Seconds between icon changes (calendar only)
```

## Serial Console Control (Optional)

You can still use the serial console to manually change the calendar icon:

- Send number **0-15** to select a specific icon
- Send **'n'** to advance to the next icon
- Send **Ctrl+D** to reload the code

## Hardware Requirements

- Adafruit Matrix Portal or compatible CircuitPython board
- 64x32 RGB Matrix display
- **No buttons required!** 
  - If you have buttons connected, they will be ignored
  - Remove button connections to avoid conflicts

## Installation

1. Copy `code.py` to your CIRCUITPY device
2. Ensure `xmasicons256.png` and `xmasicons.png` are present
3. Configure `settings.toml` with your Wi-Fi and timezone

## Timezone Setup

The code is set to Europe/Stockholm timezone. To change it, modify:

```python
TIMEZONE = os.getenv("TIMEZONE")
if TIMEZONE != "Europe/Stockholm":
    raise ValueError('Set TIMEZONE = "Europe/Stockholm" in settings.toml')
```

And set in `settings.toml`:
```
TIMEZONE = "Your/Timezone"
```

## Power Considerations

- The display runs in a loop with 0.05s updates
- Brightness is 1.0 for calendar, 0.3 for other programs
- For extended battery operation, consider reducing `PROGRAM_DURATION` or display brightness

## Troubleshooting

**Display shows error about BUTTON pins:**
- This is normal if your hardware doesn't have buttons
- The code has been modified to skip button initialization
- If you still get errors, check your hardware configuration

**Icon not changing:**
- Make sure `xmasicons256.png` is on the device
- Icon changes every 10 seconds while in calendar view
- Icon always changes when returning to calendar from other programs

**Programs not rotating:**
- Check that `time.monotonic()` is working correctly
- Verify PROGRAM_DURATION is set to a reasonable value (try 20.0)

## Development

This version was modified from the button-enabled version:
- All button GPIO setup removed
- All button event handling removed
- Automatic 20-second rotation replaces manual control
- Code is simpler and more reliable for Featherwing hardware

See `CHANGES.md` for detailed modification information.

---

Happy holidays! 🎅
