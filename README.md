# uSDX white buttons plus

Open firmware for the **uSDX+ "white button"** clone QRP transceiver (the V3.0 board with white push-buttons, 8 bands 80–10 m, ATmega328P). It is GW8RDI's uSDXOpen **4.00e** white-button build with fixes to the CAT (computer control) interface.

> ## ⚠️ BETA: not yet tested on a radio
> This build compiles and its CAT code passes host tests, but **nobody has flashed it to a radio and put it on the air yet**. Back up your stock firmware first (see below), and please [report how it went](../../issues/new?template=test-report.md), good or bad.

## Why this build

The open firmware for these clones is GW8RDI's [uSDXOpen](https://github.com/GW8RDI/uSDXOpen), built on Guido PE1NNZ's original [uSDX firmware](https://github.com/threeme3/usdx). The 4.00e white-button build had a few CAT problems that show up with WSJT-X, logging programs and other controllers. It also set up CAT differently from the stock firmware, so people upgrading had to change their PC settings.

**CAT works the same as on the stock firmware.** Your WSJT-X / Hamlib settings keep working:

| | Stock clone / Guido | GW8RDI 4.00e | **This build** |
|---|---|---|---|
| CAT speed | 38400 8N1 | 115200 | **38400 8N1** |
| CAT at power-up | on | **off** (menu CAT38K) | **on** |
| Unsolicited `TX0;`/`RX0;` on every PTT change | no | yes | **no** |

**CAT fixes** (each is marked `CATFIX` in the source):

| Fix | Why it matters |
|---|---|
| `FW;` (filter width) is answered | Hamlib/WSJT-X poll it; the old `?;` reply is linked to CAT dropping out after a couple of hours ([uSDXOpen #31](https://github.com/GW8RDI/uSDXOpen/issues/31), [PR #32](https://github.com/GW8RDI/uSDXOpen/pull/32)) |
| CAT buffer overrun fixed | A 32-character command wrote one byte past the end of the 32-byte buffer |
| Buffer cleared after each command | A short or garbled command could match on leftover bytes from an earlier one |
| `MD6;`/`MD7;`… rejected | Only MD1–MD5 (LSB USB CW FM AM) exist. Other values set an invalid mode, and the display read past the end of its mode table. Some controllers offer CW-R (`MD7;`). |
| `SM0;` S-meter added | The firmware switches its own LCD S-meter off while CAT is active, so there was no way to read signal strength over CAT. Uses the TS-480 scale (0011 = S9 = -73 dBm). |
| `IF;` reports TX/RX | It always said RX |
| `CAT_TX_CMD` off | It sent unsolicited `TX0;TX0;` / `RX0;RX0;` (meant for GW8RDI's DSP add-on board), which Hamlib reads as wrong replies |

The full change list is [`patches/catfix-vs-upstream-4.00e.diff`](patches/catfix-vs-upstream-4.00e.diff). Flash use is 31,530 of 32,256 bytes (97.7%).

Everything else (DSP, filters, bands, menus, keyer, CW decoder) is GW8RDI's 4.00e unchanged.

## Which radios

- **uSDX+ V3.0 "white button" clones only.** The sketch is configured for that board (`WHITE_BUTTONS`). Other clones (red buttons, black brick, red corners, (tr)uSDX) need different settings; don't flash this file to them as-is.
- The ATmega328P runs from a 20 MHz crystal and is programmed over the 6-pin ISP header. It has no USB bootloader, so you need a USBasp or an Arduino running ArduinoISP.

## How to install

1. **Back up the stock firmware.** Run [`tools/backup_stock_firmware.bat`](tools/backup_stock_firmware.bat) (Windows; USBasp or Arduino-as-ISP). It reads the flash, EEPROM, fuses and lock bits twice, compares the two reads, and writes a restore command.
2. **Write down your stock menu values**: Ref freq, IQ Phase, PA Bias min/max and TX Drive. These are calibration values for your radio, and the new firmware resets them.
3. **Set your callsign.** Open `firmware/uSDX_WhiteButtonsPlus/uSDX_WhiteButtonsPlus.ino`. The box at the top lists what to change: `MY_CALLSIGN`, `MY_CALLSIGN_PADDED`, `CALLSIGN_LENGTH` and `MY_NAME`. Your callsign is compiled in, which is why there is no ready-made .hex.
4. **Flash it.** Follow [`docs/FLASHING.md`](docs/FLASHING.md): wiring, the 10 nF capacitor to remove, Arduino IDE settings, and **Upload Using Programmer**.
5. **First boot:** hold **MENU** while switching on to reset the settings, then re-enter your calibration values.
6. If the tuning knob or band change runs backwards, enable `SWAP_ROTARY` / `REVERSE_BAND_CHANGE` and flash again.

To go back to stock, run the restore command the backup script saved.

## CAT / WSJT-X

Suggested WSJT-X settings: **Rig: Kenwood TS-480**, **38400** baud, 8 data bits, 1 stop bit, handshake **None**, PTT method **CAT**. On the white button, the CAT jack is the 3.5 mm TRRS socket on the back, under the "KJ" speaker-mic jack. It's **5 V TTL**, so use a 5 V USB-TTL adapter, not RS-232. [`docs/CAT.md`](docs/CAT.md) lists the commands the radio answers.

## Tests

```
python3 test/cat_host_test.py
```

This copies the real CAT receive code out of the sketch, compiles it on a PC and checks the overrun, stale-byte and `FW;` fixes. GitHub Actions also compiles the sketch for the ATmega328P on every push (see the Actions tab) and fails if it no longer fits in flash.

## Credits and licence

- **Guido PE1NNZ:** the original uSDX firmware (MIT-style permission notice, kept in the source).
- **Rob Colclough GW8RDI:** the uSDXOpen additions. **His terms allow private, non-commercial use and distribution as long as his copyright message is kept; commercial use is prohibited.**
- **S21TIP / tushroy:** published the 4.00e white-button build ([usdxpv2_BULOTI](https://github.com/tushroy/usdxpv2_BULOTI)) that this is based on.
- **N0GST:** the CATFIX changes in this repo, under the same non-commercial terms.
- The iambic keyer code is by Steven T. Elliott and others (LGPL 2.1; notice kept in the source).

See [`LICENSE.md`](LICENSE.md). This is ham-radio hobby software with **no warranty**. You are responsible for your transmitter's signal: these clones are known to need checking for harmonics and spurious emissions, so check yours with a spectrum analyzer if you can.
