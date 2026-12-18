# hisense_ac
Support for Aircon International and Hisense Mini-Splits via ESPHome

This ESPHome component provides full control and monitoring of Aircon International and Hisense mini-split air conditioning units via RS485 communication.

## About the Hisense AEH-W4A1 Controller

This component directly replaces the Hisense AEH-W4A1 (also labeled EH-W4A1) WiFi controller dongle. The AEH-W4A1 is the official smart controller for Hisense and Aircon International mini-split AC units.

The dongle plugs into a dedicated 4-pin port on the indoor unit's control board with the following pinout:
1. GND (black wire)
2. RS485 B-
3. RS485 A+
4. +5V (red wire)

It provides WiFi connectivity via 802.11 b/g/n (2.4 GHz only), cloud control through Hi-Smart Life or ConnectLife apps, and full remote monitoring/control. However, it requires internet connectivity and cloud services, which can be unreliable.

This ESPHome component plugs into the same 4-pin port, uses the same RS485 communication and 5V power, and speaks the identical Hisense protocol, but provides full local control through Home Assistant without any cloud dependency.

## Features

- **Climate Control**: Full temperature control in Fahrenheit or Celsius, with support for heating, cooling, fan-only, and dry modes.
- **Fan Modes**: Auto, low, medium, high, and quiet fan speeds.
- **Swing Control**: Horizontal and vertical swing options, including combined swing.
- **Presets**: Turbo (boost), energy-saving (eco) and sleep modes.
- **Combined commands**: Everything changed in one Home Assistant action (for example mode, setpoint and fan speed) is sent to the unit in a single frame.
- **Sensor Monitoring**: Real-time data from compressor frequency, outdoor/indoor temperatures, humidity, and more.
- **RS485 Communication**: Half-duplex RS485 with configurable RE/DE pins. Commands are acknowledged and retried, and every received frame is checked against its length byte and checksum.

## Installation

Add the following to your ESPHome YAML configuration:

```yaml
external_components:
  - source: github://pslawinski/hisense_ac

climate:
  - platform: hisense_ac
    name: "Mini Split AC"
    temperature_unit: "F"  # or "C"
    re_pin: GPIO12
    de_pin: GPIO13
    # Optional sensors (see below)
```

### Upgrading from `airconintl`

This project used to be `esphome_airconintl` with `platform: airconintl`. The old GitHub URL redirects, and `platform: airconintl` still works as a deprecated alias (it logs a warning when the config is validated). Change it to `platform: hisense_ac`; the options are the same. If your `external_components` entry lists `components: [airconintl]`, add `hisense_ac` to that list, or drop the list.

Lambdas that refer to the C++ class should use `esphome::hisense_ac::AirconClimate`.

## Configuration Options

- `temperature_unit`: Set to "F" for Fahrenheit or "C" for Celsius (default: "F").
- `re_pin`: GPIO pin for RS485 receive enable (optional, for RS485 control).
- `de_pin`: GPIO pin for RS485 transmit enable (optional, for RS485 control).
- `combine_commands`: Send all changes from one Home Assistant action in a single frame (default: `true`). Set to `false` to send each change as its own frame, the way the original dongle did.
- `receiver_always_on`: Keep the RS485 receiver enabled while transmitting, so `re_pin` never goes high (default: `false`). Useful for checking whether `re_pin` switching is involved in lost bytes. Our own frames are then heard back and ignored.
- `update_interval`: How often to poll the unit for status (default: `5s`).

### Experimental options

These use fields that were never captured from the original dongle. Their positions are an educated guess from the status frame layout (see [docs/protocol.md](docs/protocol.md)) and may do nothing, or something else, on your unit.

- `follow_me_sensor`: ID of a temperature sensor to report to the unit as its room temperature ("I Feel" / follow me). The reading is sent when it first becomes available, every `follow_me_interval`, and whenever it moves by a degree or more, converted to `temperature_unit` and clamped to 0-127. Nothing is sent while the sensor has no valid reading.
- `follow_me_sensor_unit`: `C` or `F`, the unit `follow_me_sensor` reports in. Only needed if that sensor has no `unit_of_measurement` (for example a `homeassistant` sensor).
- `follow_me_interval`: How often to resend the follow-me reading (default: `60s`).
- `beeper`: Set to `false` to clear the voice flag in every command, which should stop the unit from beeping (default: `true`).
- `somatosensory_temperature`: Sensor for status byte 24, the unit's "I Feel" temperature, in `temperature_unit`. If follow me works, this should track `follow_me_sensor`.

```yaml
sensor:
  - platform: homeassistant
    id: bedroom_temp
    entity_id: sensor.bedroom_temperature

climate:
  - platform: hisense_ac
    id: mini_split
    # ... other options
    follow_me_sensor: bedroom_temp
    follow_me_sensor_unit: F
    beeper: false
    somatosensory_temperature:
      name: "I Feel Temperature"
```

### Diagnostics

At `DEBUG` log level, every status frame that differs from the previous one logs the changed bytes, for example `Status changed: [24] 4D->32`. Bytes that change on their own (20, 21, 23, 28, 29 and 38 onward) are left out.

`send_field(byte, shift, value)` sends one raw field, `((value << 1) | 1) << shift` in frame byte `byte`, in a frame of its own. It rejects a byte outside 16-45, a shift above 7, or a value that doesn't fit in the byte, and returns whether it queued the frame. Expose it to Home Assistant with an API action:

```yaml
api:
  actions:
    - action: send_field
      variables:
        byte_index: int
        shift: int
        value: int
      then:
        - lambda: 'id(mini_split).send_field(byte_index, shift, value);'
```

Then call `esphome.<device>_send_field` from Home Assistant, for example with `byte_index: 35, shift: 2, value: 0` (voice off), and watch the log.

On an ESP8266, use the hardware UART (`tx_pin: 1`, `rx_pin: 3`, with `logger: baud_rate: 0`) and set `rx_buffer_size: 1024` under `uart:`. The default 256-byte buffer only covers about a quarter second of traffic at 9600 baud, which WiFi can occasionally block `loop()` for.

## Supported Sensors

Add optional sensors to monitor unit status:

- `compressor_frequency`: Current compressor frequency (Hz).
- `compressor_frequency_setting`: Target compressor frequency (Hz).
- `compressor_frequency_send`: Sent compressor frequency command (Hz).
- `outdoor_temperature`: Outdoor ambient temperature (°C).
- `outdoor_condenser_temperature`: Outdoor condenser temperature (°C).
- `compressor_exhaust_temperature`: Compressor exhaust temperature (°C).
- `target_exhaust_temperature`: Target exhaust temperature (°C).
- `indoor_pipe_temperature`: Indoor evaporator pipe temperature (°C).
- `humidity_setpoint`: Indoor humidity setpoint (%).
- `humidity_status`: Current indoor humidity (%).

Example sensor configuration:

```yaml
climate:
  - platform: hisense_ac
    # ... other options
    compressor_frequency:
      name: "Compressor Frequency"
    outdoor_temperature:
      name: "Outdoor Temperature"
    humidity_status:
      name: "Indoor Humidity"
```

## Hardware Setup

- **Microcontroller**: ESP8266 (e.g., ESP-12F) recommended.
- **Communication**: RS485 adapter board for UART to RS485 conversion.
- **Power**: 5V DC supply (adjustable converter recommended).
- **Connection**: Use the provided pinout to connect to the AC unit's control board.

The pinout of the connector is:
1) (Black wire) GND
2) B-
3) A+
4) (Red wire) +5V

## Protocol

`components/hisense_ac/protocol.h` builds command frames from individual fields instead of using captured byte arrays. Every settable field is written as `((value << 1) | 1) << shift`: the low bit tells the unit to apply that field, and fields with a zero flag are left alone. That's what lets a single frame change any combination of settings. The encoding was checked against all 78 frames captured from the original AEH-W4A1 dongle (`tests/golden_messages.h`).

Frames are `F4 F5`, `00 40 LEN`, a fixed header, the command byte (`0x65` set, `0x66` status), the body, a 16-bit sum of everything after `F4 F5`, and `F4 FB`. Any `F4` inside a frame is sent twice. `LEN` is the number of bytes between itself and the checksum: `0x0B` for an acknowledgement, `0x49` for the usual 82-byte status frame, and `0x97` for the 160-byte status frame some units send.

Several fields in the captured frames have unknown meanings. They're named `U<byte>_<bit>` in `protocol.h` and are sent the same way the original dongle sent them.

## Tests

```sh
tests/run_tests.sh          # protocol tests (g++ only)
tests/run_tests.sh --sim    # also simulate the component against a fake indoor unit
```

The simulation builds the component with ESPHome's host target (it clones ESPHome into `.esphome-src/` on first run) and covers combined commands, retries, a stalled `loop()`, dropped bytes, RX buffer overflow and a dead bus.

## Credits

I referenced the work of several others to make this happen:
* https://community.home-assistant.io/t/working-on-integration-for-hisense-aeh-w4a1-module/146243
* https://github.com/deiger/AirCon/
* https://github.com/simoneluconi/hisense-aeh-w4a1

This thread in particular was quite useful:
https://github.com/deiger/AirCon/issues/1

I'm using an ESP-12F (8266) with a serial to 485 adapter board and a generic adjustable DC-DC converter. I'll assume that if you're even thinking of replicating my results you're well capable of finding the necessary components on Amazon.