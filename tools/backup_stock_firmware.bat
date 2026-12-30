@echo off
REM ==========================================================================
REM  uSDX+ "white button" - back up the STOCK firmware before flashing anything
REM
REM  Works with either:
REM    - a USBasp (driver set to libusbK / libusb-win32 with Zadig), or
REM    - an Arduino running the ArduinoISP sketch (see ARDUINO_AS_ISP.md)
REM  Uses the avrdude that ships with the Arduino IDE if avrdude isn't on PATH.
REM
REM  Before running: radio on its own power, VCC (ISP pin 2) NOT connected,
REM  mic unplugged (empty jack inserted). GW8RDI warns the 10 nF cap (C24/C27)
REM  on the ISP MOSI line can corrupt ISP traffic - remove it first if you can.
REM  The script reads everything TWICE and compares, so a bad read shows.
REM ==========================================================================
setlocal enabledelayedexpansion

REM ---- find avrdude ----
set AVRDUDE=
where avrdude >nul 2>&1 && set AVRDUDE=avrdude
if "%AVRDUDE%"=="" (
  for /f "delims=" %%F in ('dir /b /s "%LOCALAPPDATA%\Arduino15\packages\arduino\tools\avrdude\avrdude.exe" 2^>nul') do set AVRDUDE=%%F
)
if "%AVRDUDE%"=="" (
  echo Could not find avrdude. Install the Arduino IDE and its "Arduino AVR Boards" package,
  echo or download avrdude from https://github.com/avrdudes/avrdude/releases
  goto end
)
REM the Arduino IDE copy of avrdude needs its config file passed explicitly
set CONF=
for %%D in ("%AVRDUDE%") do set ADIR=%%~dpD
if exist "%ADIR%..\etc\avrdude.conf" set CONF=-C "%ADIR%..\etc\avrdude.conf"
echo Using avrdude: %AVRDUDE%

REM ---- choose programmer ----
echo.
echo   1 = USBasp
echo   2 = Arduino as ISP (Uno / Nano / Mega / Leonardo running ArduinoISP)
set /p CH=Programmer [1/2]:
if "%CH%"=="2" (
  set /p PORT=Arduino COM port, e.g. COM5:
  set AVR="%AVRDUDE%" %CONF% -c stk500v1 -p m328p -P !PORT! -b 19200
) else (
  set AVR="%AVRDUDE%" %CONF% -c usbasp -p m328p -B 32
)

set OUT=stock_backup
if not exist %OUT% mkdir %OUT%

echo.
echo --- Pass 1 ---
%AVR% -U flash:r:%OUT%\stock_flash_1.hex:i -U eeprom:r:%OUT%\stock_eeprom_1.hex:i -U lfuse:r:%OUT%\lfuse.txt:h -U hfuse:r:%OUT%\hfuse.txt:h -U efuse:r:%OUT%\efuse.txt:h -U lock:r:%OUT%\lock.txt:h
if errorlevel 1 goto fail

echo --- Pass 2 (verify the reads match) ---
%AVR% -U flash:r:%OUT%\stock_flash_2.hex:i -U eeprom:r:%OUT%\stock_eeprom_2.hex:i
if errorlevel 1 goto fail

fc /b %OUT%\stock_flash_1.hex %OUT%\stock_flash_2.hex >nul || (echo FLASH READS DIFFER - do not trust this backup & goto fail)
fc /b %OUT%\stock_eeprom_1.hex %OUT%\stock_eeprom_2.hex >nul || (echo EEPROM READS DIFFER - do not trust this backup & goto fail)

echo.
echo Backup OK and verified in .\%OUT%
echo Fuses:  L=& type %OUT%\lfuse.txt & echo H=& type %OUT%\hfuse.txt & echo E=& type %OUT%\efuse.txt & echo Lock=& type %OUT%\lock.txt
(
 echo To restore the stock firmware, run in this folder:
 echo %AVR% -U flash:w:%OUT%\stock_flash_1.hex:i -U eeprom:w:%OUT%\stock_eeprom_1.hex:i
) > %OUT%\RESTORE_COMMAND.txt
echo.
type %OUT%\RESTORE_COMMAND.txt
goto end

:fail
echo.
echo *** Backup FAILED. Check pin 1 orientation, RESET wire (Arduino D10), COM port / driver,
echo     radio power, and that the mic jack is unplugged. See ARDUINO_AS_ISP.md troubleshooting. ***
:end
pause
