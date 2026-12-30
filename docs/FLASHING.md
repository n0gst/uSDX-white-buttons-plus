# Flashing the uSDX+ white button

You need one of these:
- a **USBasp** programmer (about $5–10; get one with a 10-pin to 6-pin adapter), or
- an **Arduino** running the ArduinoISP sketch ("Arduino as ISP"), described below.

## Using a USBasp

1. Install the USBasp driver: on Windows, use [Zadig](https://zadig.akeo.ie/) to set it to **libusbK** or **libusb-win32**.
2. If your USBasp has a **target-power jumper** (JP1, "5V/3.3V" or "VCC"), remove it, or don't connect the VCC pin. The radio runs on its own supply.
3. Prepare the radio (section 3 below), connect the 6-pin cable (pin 1 = MISO, see section 2), and power the radio on.
4. Back up with `tools/backup_stock_firmware.bat` (choose 1 = USBasp).
5. Arduino IDE: **Board "Arduino Uno"**, **Programmer "USBasp"**, then **Sketch → Upload Using Programmer** (section 6 has the details).

---

# Using an Arduino ("Arduino as ISP")

You don't need a USBasp. An Arduino running the **ArduinoISP** example sketch acts as the programmer, and the radio's chip (ATmega328P) is programmed through the 6-pin ISP header on the radio's board.

Sources: the ArduinoISP sketch's own header notes ([arduino/arduino-examples](https://github.com/arduino/arduino-examples)), the guide "The How-to of Programming the uSDX" in [tushroy/usdxpv2_BULOTI](https://github.com/tushroy/usdxpv2_BULOTI) (it flashed 4.00e to a white button with an Uno), and GW8RDI's warnings in the .ino.

---

## 1. Which of your Arduinos to use

| Board | Works? | Target wiring (MOSI / MISO / SCK / RESET) | Notes |
|---|---|---|---|
| **Uno (R3 or clone)** | ✅ Best choice | D11 / D12 / D13 / **D10** | The guide was written for this board. You may need the 10 µF reset cap (step 4). |
| **Nano (ATmega328P)** | ✅ | D11 / D12 / D13 / **D10** | Same as the Uno. Clones may need **Processor: "ATmega328P (Old Bootloader)"** just to load ArduinoISP onto the Nano. |
| **Mega 2560** | ✅ | D51 / D50 / D52 / **D10** | Or use the Mega's 6-pin ICSP header for MOSI/MISO/SCK. |
| **Leonardo / Micro / Pro Micro (32U4)** | ✅ | ICSP header MOSI/MISO/SCK, **D10** reset | Its D11–13 are *not* the SPI pins; use the ICSP header. Pro Micro: SPI is on 16 (MOSI), 14 (MISO), 15 (SCK). It needs no reset cap. |
| Pro Mini | ⚠️ | D11 / D12 / D13 / D10 | Works, but you need a USB-serial adapter to load ArduinoISP onto it. |
| **ESP32** | ⚠️ Not recommended | Sketch in the tushroy repo: RESET = GPIO5, hardware SPI (usually 23/19/18) | ESP32 pins are 3.3 V and **not 5 V tolerant**; the radio's MCU runs at 5 V. Use one only with a level shifter. |
| Due, Zero, other 3.3 V boards | ❌ | – | The sketch itself warns not to expose these boards' pins to 5 V. |
| Nano Every, Uno R4 | ❌ (untested) | – | Different chips; stick to the boards above. |

**Rule of thumb:** use a **5 V AVR board** (Uno, Nano, Mega or Leonardo-family).

---

## 2. The radio's ISP header

It's a 2×3 header (6 pins). On the white button it's **not labelled**, so find **pin 1**: look for a square pad, a dot or an arrow on the board. Standard AVR layout, looking down at the header:

```
   pin 1  MISO  ●  ●  VCC   pin 2     <- leave VCC UNCONNECTED (radio uses its own power)
   pin 3  SCK   ●  ●  MOSI  pin 4
   pin 5  RESET ●  ●  GND   pin 6
```

**Five wires** go from the Arduino to the radio: MISO, MOSI, SCK, RESET and GND. Don't connect VCC. The Arduino can't power the whole radio, so the radio runs on its normal 12 V supply or battery.

| Radio ISP pin | Uno/Nano | Mega | Leonardo/Micro |
|---|---|---|---|
| 1 MISO | D12 | D50 | ICSP MISO |
| 3 SCK | D13 | D52 | ICSP SCK |
| 4 MOSI | D11 | D51 | ICSP MOSI |
| 5 RESET | **D10** | **D10** | **D10** |
| 6 GND | GND | GND | GND |
| 2 VCC | – (leave off) | – | – |

---

## 3. Prepare the radio (do this before any reading or writing)

1. **Remove the 10 nF capacitor on the ISP MOSI line** (marked C24 or C27). GW8RDI warns that leaving it in can corrupt the MCU during programming. People do ask where it is (uSDXOpen issues #29 and #40), so photograph the board first and trace the MOSI pin (pin 4) to the nearby 10 nF cap.
2. **Disconnect the internal mic**: plug an empty 3.5 mm plug (or the mic) into KEY/MIC, as GW8RDI instructs.
3. Write down the stock menu values: **Ref freq, IQ Phase, PA Bias min, PA Bias max, TX Drive**.

---

## 4. Turn the Arduino into a programmer

1. Install the **Arduino IDE** (2.x is fine). In File → Preferences, tick *Show verbose output* for compile and upload, and tick *Verify code after upload*.
2. Plug in **only the Arduino** (not wired to the radio yet). Tools → Board = your Arduino (Uno, Nano, Mega or Leonardo), and Tools → Port = its COM port. Clone boards with a CH340 USB chip may need the CH340 driver.
3. File → Examples → **11.ArduinoISP → ArduinoISP** → **Upload** (the normal Upload).
4. **Uno/Nano/Mega only:** if programming later fails with "not in sync" or the wrong signature, put a **10 µF capacitor between the Arduino's RESET and GND** (the + leg to RESET). It stops the Arduino from resetting itself when avrdude connects. Remove it whenever you want to upload a normal sketch to that Arduino again.

---

## 5. Back up the stock firmware

Wire the Arduino to the radio (table above). Power the radio on, then run `tools/backup_stock_firmware.bat` and choose **Arduino**. Enter the Arduino's COM port. The script finds the avrdude that came with the Arduino IDE, reads the flash, EEPROM, fuses and lock bits twice, and compares the two reads.

(The avrdude command it uses is `avrdude -c stk500v1 -p m328p -P COMx -b 19200 ...`, the same form S21TIP used to restore a white button.)

---

## 6. Flash the firmware

1. Open `firmware/uSDX_WhiteButtonsPlus/uSDX_WhiteButtonsPlus.ino` and set your callsign (the box at the top of the file). The sketch must stay in a folder with the same name.
2. Set Tools for the **radio (the target)**, not for the programmer:
   - **Board: "Arduino Uno"**. Keep it on Uno even if your programmer is a Mega or a Leonardo: the board setting describes the chip being programmed, and the radio has an ATmega328P like the Uno.
   - **Port:** the programmer Arduino's COM port.
   - **Programmer: "Arduino as ISP"**. Watch out: *not* "ArduinoISP" and *not* "ArduinoISP.org", which are different hardware.
3. Radio powered on, wires connected.
4. **Sketch → Upload Using Programmer**, *not* plain Upload. (Plain Upload would overwrite the Arduino instead.)
5. Expect it to take a while, roughly **35 s writing and 20 s verifying**. If it finishes in a few seconds, something is wrong with the wiring. Success ends with `31530 bytes of flash verified` (this build's size) and `Avrdude done. Thank you.` The device signature must read **1E 95 0F**.
6. This doesn't touch the fuses and doesn't burn a bootloader. **Don't** use *Tools → Burn Bootloader*: it would change the radio's fuses.

---

## 7. First boot

1. Power off and remove the programming wires.
2. **Hold MENU while switching on** to reset the settings. The screen should show your callsign with `R4.00e` and `Reset settings...`.
3. Re-enter your noted **Ref freq / IQ Phase / PA Bias** values if they differ from the defaults, and check the frequency against a known signal (WWV, for example).
4. If the dial or band change goes backwards, enable `SWAP_ROTARY` and/or `REVERSE_BAND_CHANGE` in the .ino and flash again.

## Restore stock if needed
Run the restore command that `tools/backup_stock_firmware.bat` saved in `stock_backup/RESTORE_COMMAND.txt` (same programmer and port).

## Troubleshooting
| Symptom | Likely cause |
|---|---|
| `Device signature = 00 00 00` or `FF FF FF` | Wiring, pin 1 orientation reversed, radio not powered, or the RESET wire not on D10 |
| `stk500_getsync(): not in sync` | Wrong COM port, ArduinoISP not loaded, or the Uno/Nano auto-reset (add the 10 µF cap) |
| Verify errors / random bytes | The 10 nF MOSI cap still fitted, the mic still connected, or long jumper wires (keep them under 20 cm) |
| Loud noise or the radio turns on when you connect | Normal-ish (also seen with a USBasp); just make sure VCC isn't wired |
