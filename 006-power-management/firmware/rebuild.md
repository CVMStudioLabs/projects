# Rebuild the dedicated Episode 006 monitor

Prebuilt images are included. Use these steps only to change the timeout or
audit the firmware. The two files here replace the normal USB entry point
and add a small timer. No Studio changes or general GPIO privileges are needed.
Use a fresh checkout. The commands below assume a POSIX shell in this folder.

1. Set up the [Pico 2 toolchains](https://github.com/CVMStudioLabs/cvm/blob/1db099f40aff915b4f8e3a47e78a48fc5080dd1b/docs/pico2.md).
   These images use Pico SDK 2.2.0 with TinyUSB, Arm GNU 14.2.Rel1 and
   [RISC-V GCC 16](https://github.com/raspberrypi/pico-sdk-tools/releases/tag/v2.3.1-0).
   Set PICO_SDK_PATH, ARM_ROOT and RISCV_ROOT to absolute directories
   (the last two contain bin/). CMake may fetch picotool if missing.
2. Change WINDOW_MS in power.h if desired. Keep it longer than the first
   measurement. The timer starts after the monitor's startup wait.
3. Run the commands for the desired architecture.

```sh
git clone https://github.com/CVMStudioLabs/cvm.git source
cd source
git checkout --detach 1db099f40aff915b4f8e3a47e78a48fc5080dd1b
cp ../main.c ../power.h platform/pico2/
cmake -S platform/pico2 -B build/arm -DPICO_PLATFORM=rp2350-arm-s -DPICO_SDK_PATH="$PICO_SDK_PATH" -DPICO_TOOLCHAIN_PATH="$ARM_ROOT" -DCMAKE_BUILD_TYPE=Release
cmake --build build/arm
cmake -S platform/pico2 -B build/rv -DPICO_PLATFORM=rp2350-riscv -DPICO_SDK_PATH="$PICO_SDK_PATH" -DPICO_TOOLCHAIN_PATH="$RISCV_ROOT" -DCMAKE_BUILD_TYPE=Release
cmake --build build/rv
```

Use the selected UF2 in source/bin. The binary info feature identifies
"Episode 006 latch GP14/GP15". The normal Studio version does not identify
this modification. Restore the Episode 005 UF2 before repurposing either pin.
