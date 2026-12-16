# RGB Matrix Featherwing Calendar - Changes Summary

## Overview
Modified the RGB Matrix calendar code for the Featherwing version to automatically cycle through 5 programs without button controls.

## Key Changes

### 1. Removed Button Functionality
- Removed `button_up` and `button_down` GPIO initialization
- Removed button debounce logic (up_raw, up_stable, down_raw, down_stable, etc.)
- Removed all button event handling from the main loop

### 2. Auto-Rotation Between Programs
- Changed `PROGRAM_DURATION` from 30 seconds to **20 seconds**
- Programs now automatically cycle every 20 seconds:
  1. **Advent Calendar** - Shows countdown to Christmas with animated snow
  2. **Game of Life** - Conway's Game of Life simulation
  3. **Rainbow** - Rainbow animation
  4. **Ripples** - Water ripple effect
  5. **Collision** - Collision simulation
- After Collision, it loops back to Advent Calendar

### 3. Icon Changes on Calendar Return
- When returning to the Advent Calendar, the tile icon automatically changes and fades
- This happens because `switch_program()` calls `select_icon(idx + 1)` when switching to program 0
- Icons cycle every 10 seconds while in the calendar view (configurable via `ICON_CYCLE_INTERVAL`)

### 4. Simplified Main Loop
The main loop now:
- Checks elapsed time since program start
- Automatically switches programs when timer expires
- Updates the current program's display
- No manual button handling or calendar locking needed

## Configuration
- `PROGRAM_DURATION = 20.0` - Duration in seconds for each program
- `ICON_CYCLE_INTERVAL = 10.0` - How often the calendar icon changes (in seconds)

## Files Modified
- `code.py` - Main application code

## Testing
- Code compiles without syntax errors
- All programs should cycle automatically every 20 seconds
- Calendar icon fades and changes on each return to Advent Calendar

## Notes
- The board no longer needs buttons connected
- Perfect for a Featherwing display without button hardware
- Can still use serial console to manually change calendar icon (send numbers 0-15)
