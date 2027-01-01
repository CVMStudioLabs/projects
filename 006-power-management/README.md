# 006 • Thermometer power management

[Project page](https://cvmstudio.org/projects/006-power-management/) · [Schematic and wiring](hardware/schematic.pdf) · [Test sheet](hardware/bench-checklist.pdf) · [Parts](hardware/parts-list.csv)

**Prototype awaiting bench validation.** Start on a breadboard. The optional
[A1 power board](hardware/pcb/README.md) includes KiCad and fabrication files for review. Case models are pending.
This download includes both Studio applications, their drivers and dedicated
monitor images. No timer IC is needed.

## 1. Test the thermometer first

Follow [Episode 005](https://cvmstudio.org/projects/005-thermometer/) through
the USB test. Use a non-wireless Pico 2. Connect both the AHT30 (0x38) and
SSD1306 (128 × 64, 0x3D) to 3V3 OUT (36), ground (8), GP4/SDA (6) and
GP5/SCL (7). Select 0x3C in Project settings if needed. The simulator lacks
an AHT30. Stop and unplug USB. Remove the cells. **Disconnect the entire
005 button-to-diode path.** The same button and diode now have different
connections. Never wire battery voltage to GPIO, 3V3 or VBUS.

## 2. Build the switch without the Pico

Use the [schematic](hardware/schematic.pdf), including the node table on
page 2. Check the lead order of each actual transistor. Check the common
ground links in [breadboard.pdf](hardware/breadboard.pdf). The map uses no side rails. Wire Q1 and Q2, the feedback
network and SW1, then Q3 and Q4. Leave the Pico, sensor and display out. Use the hole list in hardware/breadboard.csv.
Fit a 100 ohm load rated at least 0.5 W from D1's band to ground.

Use the [test sheet](hardware/bench-checklist.pdf). Test start, hold and
manual shutdown first, then the Q3 shutdown input. Remove the test lead,
dummy load and cells before connecting any Pico pins. Stop if the circuit
starts by itself, fails to switch off or gets hot. The 36 generic ngspice
cases in hardware/latch-simulation.zip exercise the topology only.

## 3. Install the timer and application

1. Back up your work. With batteries removed, reserve GP14 and GP15 exclusively
   for this circuit. Hold BOOTSEL while connecting USB, release, and copy **one**
   UF2 from **this episode's firmware folder** to RP2350. Pick riscv for
   Hazard3 or arm for Cortex-M33. Wait for the drive to disappear. This
   replaces the monitor. The 005 and Studio monitors lack the timer even if
   they show the same version. Flash 005 again before reusing the pins.
2. In Studio v0.1.20 select **Project → Open project** and open
   software/C/project.json or software/BASIC/project.json. Choose
   **Pico 2 (Hardware)** and Debug. Run over USB to verify the display and
   measurements. USB inhibits timed shutdown. Stop the RAM run.
3. Choose **Build → Install application…**. Name it therm, select
   **Run automatically at startup**, review any replacement and install.
   Under **Build → Manage installed applications…** verify the build and
   Automatic startup. Remove USB before testing batteries.
4. For Celsius remove AHT30_FAHRENHEIT=1 in C or set fahrenheit = 0 in BASIC.
   Rebuild and reinstall after changes. ECO dims at reading six and changes
   the delay from two to ten seconds. The monitor sleeps during guest delays.

## 4. Check automatic operation

With all power removed, connect the tested switch to VSYS (39), GND (38),
GP14 (19) through R7, GP15 (20) at Q4 collector and 3V3 OUT (36) at R10.
Follow the schematic, keeping HOLD accessible for a manual cutoff. Fit three
alkaline AAs and press briefly. Q2 holds the supply while the Pico starts.

The monitor starts a 15-second window after its roughly three-second startup
wait. Press for about a quarter second during the window to restart it.
GP15 goes low while pressed. After expiry and release, GP14 goes high to
turn Q3 on and break the latch. The timer is independent of the readings.
Change WINDOW_MS in power.h and [rebuild](firmware/rebuild.md) to adjust it.

A held key, stalled monitor or wiring fault can keep power on. There is no
independent hardware timeout. Release SW1 and momentarily ground HOLD to stop
manually. Disconnect the pack if necessary. Do not leave the prototype
unattended. Record VSYS during startup, off current and loaded current before
estimating battery life. Measure current in series only.

## 5. Keep or upgrade the build

Keep the breadboard, transfer the verified wiring to perfboard, or assemble
the optional A1 board after checking part fit. Repeat the dummy-load and full tests after any
transfer. Leave room for USB, the button, battery access and sensor airflow.
The A1 board supports direct and latched configurations.
Only one path may be populated or selected at a time.

The monitor is based on [CVM 1db099f](https://github.com/CVMStudioLabs/cvm/tree/1db099f40aff915b4f8e3a47e78a48fc5080dd1b).
See firmware/rebuild.md and firmware/pico2-notices.txt. Both CPU images are
build-checked. The USB fixture tests the applications, not the physical latch.
