#!/usr/bin/env bash
# Dựng lại các tệp .hex từ mã nguồn nằm cùng chỗ ở static/firmware/. Cần: arm-none-eabi-gcc, avr-gcc, rustup target add thumbv7m-none-eabi.
# KHO: thư mục chứa mã nguồn chính thức đã giải nén: FreeRTOS-Kernel, stm32f1xx-hal-driver, cmsis-device-f1, cmsis6 (ARM-software/CMSIS_6), ArduinoCore-avr
set -euo pipefail
cd "$(dirname "$0")"
: "${KHO:?đặt KHO=thư mục chứa mã nguồn chính thức}" "${AVR:=}"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
RA=../static/firmware
HAL=$KHO/stm32f1xx-hal-driver; DEV=$KHO/cmsis-device-f1; FR=$KHO/FreeRTOS-Kernel; ARD=$KHO/ArduinoCore-avr
ARM="arm-none-eabi-gcc -mcpu=cortex-m3 -mthumb -Os -Wall -ffunction-sections -fdata-sections -ffile-prefix-map=$KHO=. -DSTM32F103xB -I. -I$T -I$DEV/Include -I$KHO/cmsis6/CMSIS/Core/Include"
LK="-T stm32f103c8.ld -Wl,--gc-sections"
sed 's/^\/\* #define HAL_\(.*\)_MODULE_ENABLED.*//' "$HAL/Inc/stm32f1xx_hal_conf_template.h" | grep -vE '^#define HAL_(CAN|CAN_LEGACY|CEC|ETH|DAC|HCD|I2S|NAND|NOR|PCCARD|SD|SRAM|MMC|PCD|IRDA|SMARTCARD)_MODULE_ENABLED' > "$T/stm32f1xx_hal_conf.h"

$ARM $LK -nostdlib -o "$T/bp_thanh_ghi.elf" "$RA/bp_thanh_ghi.c" -lgcc
CHUNG="$DEV/Source/Templates/gcc/startup_stm32f103xb.s $DEV/Source/Templates/system_stm32f1xx.c --specs=nano.specs --specs=nosys.specs"
$ARM $LK -o "$T/bp_do_toc_do.elf" "$RA/bp_do_toc_do.c" $CHUNG -lm 2>"$T/l" || { cat "$T/l"; exit 1; }
$ARM $LK -o "$T/bp_loi.elf" "$RA/bp_loi.c" $CHUNG 2>"$T/l" || { cat "$T/l"; exit 1; }
$ARM $LK -I"$FR/include" -I"$FR/portable/GCC/ARM_CM3" -o "$T/bp_freertos.elf" "$RA/bp_freertos.c" "$FR"/{tasks,queue,list,timers}.c "$FR/portable/GCC/ARM_CM3/port.c" "$FR/portable/MemMang/heap_4.c" $CHUNG 2>"$T/l" || { cat "$T/l"; exit 1; }
$ARM $LK -w -DUSE_HAL_DRIVER -I"$HAL/Inc" -o "$T/bp_hal.elf" "$RA/bp_hal.c" "$HAL"/Src/stm32f1xx_hal{,_cortex,_dma,_exti,_flash,_gpio,_rcc,_rcc_ex,_tim,_tim_ex,_uart}.c $CHUNG 2>"$T/l" || { cat "$T/l"; exit 1; }
for t in bp_thanh_ghi bp_do_toc_do bp_loi bp_freertos bp_hal; do arm-none-eabi-objcopy -O ihex "$T/$t.elf" "$RA/$t.hex"; done

(cd rust && cargo build --release --quiet)
for t in bp_rust bp_rust_ngat bp_rtic bp_embassy; do arm-none-eabi-objcopy -O ihex "${CARGO_TARGET_DIR:-rust/target}/thumbv7m-none-eabi/release/$t" "$RA/$t.hex"; done

A="-mmcu=atmega328p -DF_CPU=16000000L -Os -ffunction-sections -fdata-sections"
"${AVR}avr-gcc" $A -Wall -Wl,--gc-sections -o "$T/uno_thanh_ghi.elf" "$RA/uno_thanh_ghi.c"
A="$A -w -flto -DARDUINO=10819 -DARDUINO_AVR_UNO -DARDUINO_ARCH_AVR -I$ARD/cores/arduino -I$ARD/variants/standard"
mkdir "$T/o"
for f in "$ARD"/cores/arduino/*.c; do "${AVR}avr-gcc" $A -std=gnu11 -c "$f" -o "$T/o/$(basename "$f").o"; done
for f in "$ARD"/cores/arduino/*.cpp; do "${AVR}avr-g++" $A -std=gnu++11 -fpermissive -fno-exceptions -fno-threadsafe-statics -c "$f" -o "$T/o/$(basename "$f").o"; done
"${AVR}avr-gcc" $A -x assembler-with-cpp -c "$ARD/cores/arduino/wiring_pulse.S" -o "$T/o/pulse.o"
"${AVR}avr-g++" $A -std=gnu++11 -fpermissive -fno-exceptions -fno-threadsafe-statics -include Arduino.h -x c++ -c "$RA/uno_arduino.ino" -o "$T/o/ino.o"
"${AVR}avr-gcc" $A -fuse-linker-plugin -Wl,--gc-sections -o "$T/uno_arduino.elf" "$T"/o/*.o -lm
for t in uno_thanh_ghi.c uno_arduino.ino; do "${AVR}avr-objcopy" -O ihex -R .eeprom "$T/${t%.*}.elf" "$RA/${t%.*}.hex"; done
ls -l "$RA"
