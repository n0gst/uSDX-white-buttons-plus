# Changelog

## beta 1 (2026-12-23)

The first public build, based on GW8RDI uSDXOpen **4.00e** for the white-button board. The source is `400e-WHITE-BUTTONS.ino` from [tushroy/usdxpv2_BULOTI](https://github.com/tushroy/usdxpv2_BULOTI), commit `6c31da9`. The radio still shows `R4.00e`, so the EEPROM layout is unchanged.

**Not yet tested on a radio.**

CAT behaves like the stock clone firmware:
- 38400 baud 8N1 (`CAT_FAST` off)
- CAT on at power-up (`cat_enabled` defaults to true)
- no unsolicited `TX0;`/`RX0;` messages (`CAT_TX_CMD` off)

CAT fixes:
- `FW;` filter-width query answered, and `FWnnnn;` accepted
- `SM;` / `SM0;` S-meter on the TS-480 scale
- `IF;` reports TX/RX
- `MD` rejects modes other than 1–5
- the CAT buffer overrun (a 32-character command) fixed
- the CAT buffer cleared after each command

Other changes:
- the callsign and name are set to the placeholders `NOCAL` / `OP`; `CALLSIGN_LENGTH` is 5
- a "customize before flashing" box at the top of the sketch
