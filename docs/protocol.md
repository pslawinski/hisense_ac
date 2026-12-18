# Protocol notes

Framing, checksums and byte stuffing are described in `components/hisense_ac/protocol.h`
and the README. This page is about what the bytes mean.

**Status:** only the fields marked *captured* were seen in frames from the original
AEH-W4A1 dongle (`tests/golden_messages.h`). Everything else is an **unverified
assumption** derived from the status frame layout (`device_status.h`), and needs
testing on a real unit before it is relied on.

## Set command (0x65) body

Every field is written as `((value << 1) | 1) << shift`. The low bit is the change
flag; fields whose flag is 0 are left alone by the indoor unit.

The assumed mapping: the command body is the status struct with the read-only bytes
removed, and each 1-bit status flag becomes a 2-bit (flag, value) pair, so one status
byte of eight flags becomes two command bytes. The flags in the high half of the
status byte go in the lower-numbered command byte.

Byte indexes are positions in the unstuffed frame (`F4 F5` is 0 and 1, the command
byte is 13, the body is 14 to 45).

| Byte | Shift | Field | Bits | Status source | Notes |
|---:|---:|---|---:|---|---|
| 16 | 0 | fan speed | 7 | 16 `wind_status` | **captured** (`FIELD_FAN`) |
| 17 | 0 | sleep | 7 | 17 `sleep_status` | **captured** (`FIELD_SLEEP`) |
| 18 | 2 | power | 1 | 18 `run_status` | **captured** (`FIELD_POWER`) |
| 18 | 4 | mode | 3 | 18 `mode_status` | **captured** (`FIELD_MODE`) |
| 19 | 0 | setpoint | 7 | 19 | **captured** (`FIELD_TEMP`) |
| 20 | 0 | humidity setpoint | 7 | 22 | unverified |
| 21 | 0 | I Feel / somatosensory (follow-me) temperature | 7 | 24 | unverified (`FIELD_SOMATO_TEMP`) |
| 22 | 0 | somatosensory compensation ctrl | 3 | 25 low 3 bits | unverified (`FIELD_SOMATO_CTRL`, 1 = use byte 21) |
| 23 | 0 | Fahrenheit display | 1 | 26 | **captured** (`FIELD_UNIT_F`) |
| 23 | 2 | temperature compensation? | ? | 26 | **captured** as always-0 `FIELD_U23_2`; meaning unverified |
| 24 | 0 | timer | ? | 27 | unverified; **captured** as `U24_0` = 0 in the power-off frame |
| 25-30 | | clock, power-on timer, power-off timer (hour, minute each) | | 28-33 | unverified; **captured** `U29_0` = 0 in the power-off frame (power-off hour?) |
| 31 | 0 | wind_door | ? | 34 low nibble | unverified; **captured** `U31_0` = 0 with vertical swing changes |
| 31 | 4 | drying | ? | 34 high nibble | unverified; **captured** `U31_4` = 0 with mode changes |
| 32 | 0 | heat (heating air) | 1 | 35 bit 4 | unverified; **captured** `U32_0` = 0 with mode changes and power off |
| 32 | 2 | nature (natural wind) | 1 | 35 bit 5 | unverified |
| 32 | 4 | left_right (horizontal swing) | 1 | 35 bit 6 | **captured** (`FIELD_H_SWING`) |
| 32 | 6 | up_down (vertical swing) | 1 | 35 bit 7 | **captured** (`FIELD_V_SWING`) |
| 33 | 0 | dual_frequency | 1 | 35 bit 0 | unverified; **captured** `U33_0` = 0 in the power-off frame |
| 33 | 2 | efficient (turbo) | 1 | 35 bit 1 | **captured** (`FIELD_TURBO`) |
| 33 | 4 | low_electricity (eco) | 1 | 35 bit 2 | **captured** (`FIELD_ECO`) |
| 33 | 6 | low_power | 1 | 35 bit 3 | unverified; **captured** `U33_6` = 0 in power-off and turbo frames |
| 34 | 0 | outdoor_clear | 1 | 36 bit 4 | unverified |
| 34 | 2 | indoor_clear | 1 | 36 bit 5 | unverified |
| 34 | 4 | swap | 1 | 36 bit 6 | unverified |
| 34 | 6 | dew (fresh) | 1 | 36 bit 7 | unverified |
| 35 | 0 | smoke | 1 | 36 bit 0 | unverified; **captured** `U35_0` = 0 in the power-off frame |
| 35 | 2 | voice (beeper) | 1 | 36 bit 1 | unverified (`FIELD_VOICE`, 0 = silent) |
| 35 | 4 | mute (quiet) | 1 | 36 bit 2 | **captured** (`FIELD_QUIET`) |
| 35 | 6 | smart_eye | 1 | 36 bit 3 | unverified |
| 36 | 0 | indoor_led | 1 | 37 bit 4 | unverified |
| 36 | 2 | indicate_led | 1 | 37 bit 5 | unverified |
| 36 | 4 | display_led | 1 | 37 bit 6 | unverified |
| 36 | 6 | back_led | 1 | 37 bit 7 | the captured **display** toggle is at this position (`FIELD_DISPLAY`), not at shift 4 as the mapping predicts |
| 37 | 0 | indoor_electric | 1 | 37 bit 0 | unverified |
| 37 | 2 | right_wind | 1 | 37 bit 1 | unverified; **captured** `U37_2` = 0 with horizontal swing changes |
| 37 | 4 | left_wind | 1 | 37 bit 2 | unverified; **captured** `U37_4` = 0 with horizontal swing changes |
| 37 | 6 | filter_reset | 1 | 37 bit 3 | unverified |

Where an unknown captured field (`U<byte>_<shift>`) lines up with an assumed field, the
captured context fits the assumption (for example `U37_2`/`U37_4`, sent with horizontal
swing changes, would be the right/left wind flags), but that is still not proof.

## Status frame (0x66 reply)

Byte indexes in the 82-byte frame; see `device_status.h` for the full struct.

| Byte | Meaning | Notes |
|---:|---|---|
| 16 | fan speed (`wind_status`: 0, 2, 10, 14, 18) | used |
| 17 | sleep | |
| 18 | direction / run / mode | used |
| 19 | setpoint (some units report C even in F mode) | used |
| 20 | room temperature, in the display unit | used; volatile |
| 21 | indoor pipe temperature | used; volatile |
| 22 | humidity setpoint | |
| 23 | humidity | volatile |
| 24 | somatosensory (I Feel) temperature | `somatosensory_temperature` sensor |
| 25 | somatosensory compensation ctrl (bits 0-2) / compensation (bits 3-7) | |
| 26 | Fahrenheit display / temperature compensation | |
| 27 | timer | |
| 28, 29 | clock hour, minute | volatile |
| 30-33 | power-on and power-off timer | |
| 34 | wind_door / drying | |
| 35-37 | feature flags (see the set command table) | |
| 38 onward | faults, compressor, outdoor unit | volatile; see `device_status.h` |

The status diff log (DEBUG) skips the bytes marked volatile here.
