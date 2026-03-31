# ESP8266 MicroPython — DHT11 Environmental Sensor

A MicroPython project for the NodeMCU CP2102 ESP-12E that reads temperature and humidity from a DHT11 sensor and sends the data to a Ruby server over WiFi.

---

## Hardware

| Component | Details |
|-----------|---------|
| Board | NodeMCU CP2102 ESP-12E |
| Chip | ESP8266EX, 4MB flash |
| Sensor | DHT11 temperature + humidity |
| Interface | USB-A to Micro-USB (data cable required) |

### Wiring
[NodeMCU](photos/IMG_6134.jpg)
[Wiring](photos/IMG_6131.jpg)
[DHT11](photos/IMG_6136 2.jpg)

| DHT11 pin | NodeMCU pin |
|-----------|-------------|
| VCC(+)    | 3.3V |
| GND(-)    | GND |
| DATA(out) | D4 (GPIO2) |

---

## Requirements

- Python 3.x
- esptool
- mpremote
- macOS CP2102 driver (Silicon Labs VCP)

---

## Setup

### 1. Install the CP2102 driver (macOS)

```bash
brew install --cask silicon-labs-vcp-driver
```

After installing, go to System Settings → Privacy & Security and click Allow for the Silicon Labs extension. Unplug and replug the board.

Verify the port appears:

```bash
ls /dev/cu.*
# Should show /dev/cu.SLAB_USBtoUART
```

### 2. Install esptool and mpremote

```bash
pip install esptool mpremote
```

### 3. Check chip info

```bash
esptool.py --port /dev/cu.SLAB_USBtoUART --baud 115200 flash_id
```

Confirm flash size is detected correctly before flashing.

---

## Flashing MicroPython

### Download firmware

Go to https://micropython.org/download/ESP8266_GENERIC/ and download the latest stable `.bin` file.

- 4MB flash (most boards): use `ESP8266_GENERIC-vX.X.X.bin`
- 512KB flash: use `ESP8266_GENERIC_512K-vX.X.X.bin`

### Erase flash

```bash
esptool.py --port /dev/cu.SLAB_USBtoUART --baud 115200 erase_flash
```

### Write flash (4MB board)

```bash
esptool.py --port /dev/cu.SLAB_USBtoUART --baud 115200 write_flash \
  --flash_size=detect 0x0 ESP8266_GENERIC-v1.27.0.bin
```

### Write flash (512KB board)

```bash
esptool.py --port /dev/cu.SLAB_USBtoUART --baud 115200 write_flash \
  --flash_size=512KB --flash_mode=dout 0x0 ESP8266_GENERIC_512K-v1.27.0.bin
```

---

## mpremote Usage

### Connect to REPL

```bash
mpremote connect /dev/cu.SLAB_USBtoUART
```

Hit Enter a couple of times to get the `>>>` prompt. Exit with Ctrl+X.

Note: garbage characters on connect are normal — the ESP8266 ROM bootloader outputs at 74880 baud before MicroPython takes over at 115200.

### Copy a file to the board

```bash
mpremote connect /dev/cu.SLAB_USBtoUART sleep 1 fs cp main.py :main.py
```

The `sleep 1` gives the board time to settle before mpremote enters raw repl mode.

### List files on the board

```bash
mpremote connect /dev/cu.SLAB_USBtoUART fs ls
```

### Run a script

```bash
mpremote connect /dev/cu.SLAB_USBtoUART sleep 1 run main.py
```

### Reset the board

```bash
mpremote connect /dev/cu.SLAB_USBtoUART reset
```

---

## Sensor Script

Save as `main.py` and upload to the board. It auto-runs on boot.

```python
import dht
import machine
import time

sensor = dht.DHT11(machine.Pin(2))  # D4 = GPIO2

while True:
    sensor.measure()
    temp = sensor.temperature()
    hum = sensor.humidity()
    print("Temperature: {}C  Humidity: {}%".format(temp, hum))
    time.sleep(5)
```

Upload:

```bash
mpremote connect /dev/cu.SLAB_USBtoUART sleep 1 fs cp main.py :main.py
```

---

## Baud Rates

| Baud rate | Used for |
|-----------|---------|
| 115200 | Flashing and MicroPython REPL (standard) |
| 460800 | Faster flashing (not always stable) |
| 74880 | ESP8266 ROM bootloader messages |

---

## Troubleshooting

**Port not showing up in `ls /dev/cu.*`**
- Approve the Silicon Labs system extension in System Settings → Privacy & Security
- Try a different USB cable — many cables are charge-only and have no data lines
- Run `system_profiler SPUSBDataType | grep -A 5 "CP210"` to check if macOS sees the hardware

**`Resource busy` error from esptool**
- Another process (screen, mpremote) is holding the port open
- Run `killall screen` then retry

**Garbage characters in terminal**
- Normal on connect — the ROM bootloader runs at 74880 baud
- Connect at 115200 and press Enter for the `>>>` prompt

**`could not enter raw repl` from mpremote**
- Add `sleep 1` between connect and the file command
- Run `pip install --upgrade mpremote`

**Flash write fails or board won't boot after flashing**
- Make sure you used the correct firmware for your flash size
- For 512KB boards, `--flash_mode=dout` is required
- Run `esptool flash_id` to confirm your actual flash size before flashing

**Hard reset hangs at end of flashing**
- Press the RST button on the board to unstick it
- The flash usually completed successfully — try connecting to the REPL before reflashing
- Add `--no-stub` to the write_flash command if it keeps hanging

---

## GPIO Pin Reference

| NodeMCU label | GPIO number |
|---------------|-------------|
| D0 | GPIO16 |
| D1 | GPIO5 |
| D2 | GPIO4 |
| D3 | GPIO0 |
| D4 | GPIO2 |
| D5 | GPIO14 |
| D6 | GPIO12 |
| D7 | GPIO13 |
| D8 | GPIO15 |
| A0 | ADC0 (analog, 0–1V only) |

All GPIO pins are 3.3V logic. Never connect 5V signals directly.
