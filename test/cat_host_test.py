#!/usr/bin/env python3
"""Host test for the CAT receive path of the uSDX white buttons plus firmware.

It copies the real serialEvent() and Command_GetFW() functions out of the sketch,
compiles them on a PC with g++ and small stand-ins for the Arduino serial port,
and checks the CATFIX behaviour:
  * a 32-character command no longer writes past the end of CATcmd[32]
  * the buffer is cleared after each command (no stale bytes)
  * FW; is answered with the filter width

Usage:  python3 test/cat_host_test.py [path/to/sketch.ino]
Needs:  python3 and g++.
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKETCH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, '..', 'firmware', 'uSDX_WhiteButtonsPlus', 'uSDX_WhiteButtonsPlus.ino')


def function(src, header):
    """Return the full text of the function whose definition starts with `header`."""
    i = src.index(header)
    j = src.index('{', i)
    depth = 0
    for k in range(j, len(src)):
        if src[k] == '{':
            depth += 1
        elif src[k] == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
    raise ValueError('unbalanced braces in ' + header)


src = open(SKETCH, encoding='latin-1').read().replace('\r', '')
serial_event = function(src, 'void serialEvent()')
get_fw = function(src, 'void Command_GetFW()')
labels = re.search(r'const char\* filt_label\[N_FILT \+ 1\] = \{[^}]*\};', src).group(0)
size = re.search(r'#define CATCMD_SIZE\s+(\d+)', src).group(1)

harness = r'''
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <string>
#include <deque>
#define N_FILT 7
#define CATCMD_SIZE %s
struct FakeSerial {
  std::deque<char> in; std::string out;
  int available() { return (int)in.size(); }
  char read() { char c = in.front(); in.pop_front(); return c; }
  void print(const char *s) { out += s; }
  void print(char c) { out += c; }
} Serial;
unsigned long millis() { return 0; }
void delay(int) {}
volatile unsigned long rxend_event;
volatile unsigned char cat_ptr = 0, filt = 2;
char CATcmd[CATCMD_SIZE + 8];          // 8 guard bytes after the real buffer
%s
std::string seen;                      // what analyseCATcmd() was given
%s
void analyseCATcmd() {
  if (CATcmd[0] == 'F' && CATcmd[1] == 'W' && CATcmd[2] == ';') { Command_GetFW(); return; }
  seen += std::string(CATcmd) + "|";
}
%s
static int fails = 0;
#define CHECK(c, msg) do { if (c) printf("PASS  %%s\n", msg); else { printf("FAIL  %%s\n", msg); fails++; } } while (0)
static void feed(const char *s) { for (; *s; s++) { Serial.in.push_back(*s); serialEvent(); } }
int main() {
  for (int i = 0; i < CATCMD_SIZE + 8; i++) CATcmd[i] = i < CATCMD_SIZE ? 0 : 0x55;
  // 32 characters ending in ';' (the old code wrote CATcmd[32] = 0)
  feed("XX34567890123456789012345678901;");
  bool guard = true;
  for (int i = CATCMD_SIZE; i < CATCMD_SIZE + 8; i++) if (CATcmd[i] != 0x55) guard = false;
  CHECK(guard, "32-char command does not write past CATcmd[]");
  CHECK(Serial.out.find("E;") != std::string::npos, "over-long command is answered with E;");
  Serial.out.clear(); seen.clear();
  feed("FA00014074000;");
  CHECK(CATcmd[13] == 0, "buffer is cleared after each command (no stale ';' at [13])");
  CHECK(seen == "FA00014074000;|", "normal command reaches analyseCATcmd intact");
  filt = 2; feed("FW;"); CHECK(Serial.out == "FW2400;", "FW; with the 2400 Hz filter -> FW2400;");
  Serial.out.clear(); filt = 0; feed("FW;"); CHECK(Serial.out == "FW4000;", "FW; with Full -> FW4000;");
  Serial.out.clear(); filt = 4; feed("FW;"); CHECK(Serial.out == "FW0500;", "FW; with 500 Hz -> FW0500;");
  printf(fails ? "\n%%d test(s) FAILED\n" : "\nall CAT host tests passed\n", fails);
  return fails ? 1 : 0;
}
''' % (size, labels, get_fw, serial_event)

with tempfile.TemporaryDirectory() as d:
    cpp, exe = os.path.join(d, 'cat_test.cpp'), os.path.join(d, 'cat_test')
    open(cpp, 'w').write(harness)
    subprocess.run(['g++', '-std=c++14', '-w', '-o', exe, cpp], check=True)
    sys.exit(subprocess.run([exe]).returncode)
