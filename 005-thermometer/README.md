# 005 • Pico 2 thermometer

[Project page](https://cvmstudio.org/projects/005-thermometer/) · [Printable quick start](README.pdf) · [Parts](hardware/parts-list.csv)

Start with USB power. The two Studio projects read a real AHT30 and show
temperature and humidity on a 128 × 64 SSD1306. Use USB to test it, then hold a button
to take a reading from three AA cells. Release to turn off on batteries.
No latch, extra GPIO connections or enclosure files are needed.

1. Install [CVM Studio v0.1.20](https://github.com/CVMStudioLabs/cvm/releases/tag/v0.1.20)
   and extract the entire project ZIP to a writable folder.
2. With power disconnected, connect both 3.3 V compatible breakouts in parallel
   to Pico 2 pin 36 (3V3 OUT), pin 8 (GND), pin 6 (GP4 SDA) and pin 7 (GP5 SCL).
   Check the signal names on each breakout. This project uses 0x38 and 0x3D.
   For 0x3C change the OLED address in Project settings.
3. The original Studio v0.1.20 monitor lacks AHT30 support. If your Pico 2
   monitor already reports SLEEP1 in INFO and 38 in DEVICES, keep it.
   Otherwise back up existing work first. The next step replaces the firmware.
   Use the project UF2, not the monitor exported by v0.1.20.
4. On the non-wireless Pico 2, unplug USB and remove any external supply.
   Hold BOOTSEL while reconnecting a USB data cable, then release. Copy **one**
   file from firmware to RP2350. Use cvmmon-pico2-riscv.uf2 for Hazard3
   or cvmmon-pico2-arm.uf2 for Cortex-M33. Wait for the drive to disappear.
5. In Studio select **Project → Open project** and choose software/C/project.json
   or software/BASIC/project.json. Select **Pico 2 (Hardware)** from Target,
   then Debug build type and Run. Choose the board port. Studio remembers
   the USB selection locally. The simulator has no AHT30 model.
6. Compare Console with the OLED. Expect Fahrenheit and % RH every 2–3 seconds.
   After five bright readings, the display dims and pauses about ten seconds
   between updates. Warm the sensor briefly to see a change. Stop ends the
   RAM run. The OLED can retain a frozen frame. Rebuild after editing.
7. For Celsius remove AHT30_FAHRENHEIT=1 from C build definitions or
   set fahrenheit = 0 in main.bas. Remove AHT30_ECO=1 or set eco = 0 for
   normal brightness. BASIC calls the included C driver for I²C and CRC.
   The C build optionally accepts AHT30_STATUS=1 for a reading counter.

If the screen stays blank check the display controller and address. If
the display initializes but the sensor fails, check the monitor and wiring
with power disconnected. AHT30 error 2 indicates no response, 3 a rejected
operation, 4 a timeout and 6 a checksum error. Studio's built-in TMP102
thermometer is a different project.

## Make it portable on a breadboard

1. Stop the RAM run. Choose **Build → Install application…**, give it a short
   name such as therm, check **Run automatically at startup** and review any
   replacement before installing. Under **Build → Manage installed applications…**
   choose **Verify** and check for Automatic and a matching build. Run alone
   does not survive a power cycle.
2. Unplug USB. With the cells out, wire the [simple switch](hardware/schematic.pdf).
   Connect the three-AA alkaline holder positive to a normally open momentary
   button, then to the plain end of a 1N5819. Its banded end goes to VSYS
   (physical 39). Holder negative goes to GND (38). Leave VBUS (40) unused.
   Never connect the cells to 3V3 or GPIO.
3. Before connecting the Pico, check polarity at the output with a meter.
   Remove the cells before changing connections. The Pico 2 accepts 1.8–5.5 V
   at VSYS. Stop if the board resets, parts heat up or voltage is out of range.
4. Fit the cells with USB disconnected. Hold the button through the roughly
   three-second startup wait and first measurement. **Keep holding to read.**
   Releasing the button cuts power. USB can keep the display running.

For hands-free operation see [Episode 006](https://cvmstudio.org/projects/006-power-management/).
Remove the direct switch path before fitting its latch. For the optional A1 PCB use the two 005 jumper positions shown in the 006 board guide. Keep this monitor
if you are building only Episode 005.

## Scope and provenance

The USB C design was demonstrated on Hazard3. The packaged C and BASIC
projects were tested with the v0.1.20 Linux tools and a simulated USB peer.
Arm firmware is build-checked. The battery wiring awaits physical validation. No battery-life claim is made.
Project code and monitor firmware derive from
[CVM commit 1db099f](https://github.com/CVMStudioLabs/cvm/tree/1db099f40aff915b4f8e3a47e78a48fc5080dd1b).
The UF2s and third-party notices come from the corresponding
[firmware CI build](https://github.com/CVMStudioLabs/cvm/actions/runs/53038765137).
See [build instructions](https://github.com/CVMStudioLabs/cvm/blob/1db099f40aff915b4f8e3a47e78a48fc5080dd1b/docs/pico2.md),
the MIT license and firmware/pico2-notices.txt.
