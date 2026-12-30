# CAT reference

The radio emulates a subset of the **Kenwood TS-480** CAT protocol: ASCII commands ending in `;`.

- **Port:** the 3.5 mm TRRS CAT jack on the back, under the "KJ" speaker-mic jack. **5 V TTL** serial (the ATmega's own UART), so use a 5 V USB-TTL adapter. RS-232 levels will damage the radio.
- **Settings:** 38400 baud, 8 data bits, no parity, 1 stop bit, no handshake. CAT is on at power-up. The **CAT38K** menu item turns it off and on.
- **Hamlib / WSJT-X:** choose *Kenwood TS-480*, PTT method *CAT*.
- **Shared pins:** the serial pins are shared with the LCD data lines. While CAT is active, the firmware turns off its own LCD S-meter to reduce display traffic.
- Unknown commands are answered with `?;`, and a command longer than 31 characters with `E;`.

## Commands

| Command | Reply | Notes |
|---|---|---|
| `FA;` | `FA00007074000;` | Frequency (11 digits, Hz) |
| `FAnnnnnnnnnnn;` | – | Set frequency. Ignored outside 1.5–60 MHz |
| `IF;` | 37-character TS-480 status | Frequency, mode, and **TX/RX at position 28** (CATFIX) |
| `MD;` | `MDn;` | Mode: 1 LSB, 2 USB, 3 CW, 4 FM, 5 AM |
| `MDn;` | – | Set mode. **Only 1–5**; anything else gets `?;` (CATFIX) |
| `SM;` / `SM0;` | `SM0nnnn;` | S-meter, TS-480 scale: 0011 = S9 = -73 dBm, 6 dB per step below S9, about 6.7 dB per step above. 0000 while transmitting (CATFIX) |
| `FW;` | `FWnnnn;` | Current filter width in Hz ("Full" is reported as 4000) (CATFIX) |
| `FWnnnn;` | – | Accepted and ignored; set the filter on the radio (CATFIX) |
| `TX;` `TX0;` `TX1;` `TX2;` | – | Transmit |
| `RX;` | `RX0;` | Receive |
| `ID;` | `ID020;` | TS-480 identity |
| `PS;` | `PS1;` | Power status (always on) |
| `AI;` | `AI0;` | Auto-information (always off) |
| `RT1;` `XT1;` `RC;` `RTS…` `XO…` | | RIT / XIT, from upstream (GW8RDI's `RTS` and `XO` are his own extensions) |
| `AG0…` `FL0…` `RS;` `VXn` | | Upstream; used by some programs |
| `UK` `UD;` `UA` | | Upstream remote-control extensions (key press, display contents, audio streaming) |

Every CATFIX change is marked `CATFIX` in the source. The full diff against the upstream 4.00e white-button build is in [`../patches/catfix-vs-upstream-4.00e.diff`](../patches/catfix-vs-upstream-4.00e.diff).

## Not available over CAT

VFO A/B selection, split, RF power or SWR meter readings, and power off. RigCYD and other controllers should hide these.
