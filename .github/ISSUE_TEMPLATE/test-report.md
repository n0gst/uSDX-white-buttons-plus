---
name: Test report
about: Tell us how the firmware worked on your radio (good or bad)
title: "Test report: "
labels: test-report
---

**Radio:** (e.g. uSDX+ V3.0 white button, bought from ..., year)
**Firmware commit or date:**
**Programmer:** USBasp / Arduino as ISP (which board)

**Flashing**
- [ ] Stock backup read OK (both reads matched)
- [ ] Removed the 10 nF cap on ISP MOSI (C24/C27)
- [ ] Flash + verify OK
- [ ] Settings reset at first boot (MENU held)

**On the radio**
- [ ] Receives on all bands
- [ ] Transmits (which bands / modes, power measured?)
- [ ] Tuning knob direction correct (or needed SWAP_ROTARY / REVERSE_BAND_CHANGE)
- [ ] Frequency accurate after setting Ref freq

**CAT** (program and version, e.g. WSJT-X 2.7 / Hamlib TS-480)
- [ ] Connects at 38400
- [ ] Frequency / mode follow the radio
- [ ] PTT over CAT works
- [ ] Runs for 2+ hours without CAT errors
- [ ] S-meter reading (SM0;) looks sensible

**What went wrong / notes:**
