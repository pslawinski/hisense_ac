from esphome.components import climate, sensor, uart
import esphome.config_validation as cv
import esphome.codegen as cg
import esphome.final_validate as fv
import esphome.pins as pins
from esphome.const import (
    CONF_BEEPER,
    CONF_ID,
    CONF_UNIT_OF_MEASUREMENT,
    CONF_OUTDOOR_TEMPERATURE,
    DEVICE_CLASS_TEMPERATURE,
    DEVICE_CLASS_HUMIDITY,
    DEVICE_CLASS_FREQUENCY,
    ICON_THERMOMETER,
    ICON_WATER_PERCENT,
    STATE_CLASS_MEASUREMENT,
    UNIT_CELSIUS,
    UNIT_PERCENT,
    UNIT_HERTZ,
)

CODEOWNERS = ["@pslawinski"]
DEPENDENCIES = ["climate"]
AUTO_LOAD = ["sensor"]
CONF_COMPRESSOR_FREQUENCY = "compressor_frequency"
CONF_COMPRESSOR_FREQUENCY_SETTING = "compressor_frequency_setting"
CONF_COMPRESSOR_FREQUENCY_SEND = "compressor_frequency_send"
CONF_OUTDOOR_CONDENSER_TEMPERATURE = "outdoor_condenser_temperature"
CONF_COMPRESSOR_EXHAUST_TEMPERATURE = "compressor_exhaust_temperature"
CONF_TARGET_EXHAUST_TEMPERATURE = "target_exhaust_temperature"
CONF_INDOOR_PIPE_TEMPERATURE = "indoor_pipe_temperature"
CONF_HUMIDITY_SETPOINT = "humidity_setpoint"
CONF_HUMIDITY_STATUS = "humidity_status"
CONF_TEMPERATURE_UNIT = "temperature_unit"
CONF_RE_PIN = "re_pin"
CONF_DE_PIN = "de_pin"
CONF_COMBINE_COMMANDS = "combine_commands"
CONF_RECEIVER_ALWAYS_ON = "receiver_always_on"
CONF_FOLLOW_ME_SENSOR = "follow_me_sensor"
CONF_FOLLOW_ME_SENSOR_UNIT = "follow_me_sensor_unit"
CONF_FOLLOW_ME_INTERVAL = "follow_me_interval"
CONF_SOMATOSENSORY_TEMPERATURE = "somatosensory_temperature"

hisense_ac_ns = cg.esphome_ns.namespace("hisense_ac")
AirconClimate = hisense_ac_ns.class_("AirconClimate", cg.PollingComponent, climate.Climate, uart.UARTDevice)

CONFIG_SCHEMA = cv.All(
    climate.climate_schema(AirconClimate)
    .extend(
        {
            cv.GenerateID(): cv.declare_id(AirconClimate),
            cv.Optional(CONF_TEMPERATURE_UNIT, default="F"): cv.one_of("C", "F", upper=True),
            # Send all changes from one Home Assistant action in a single frame.
            # Set to false to send each change as its own frame instead.
            cv.Optional(CONF_COMBINE_COMMANDS, default=True): cv.boolean,
            # Keep the RS485 receiver enabled while transmitting (re_pin stays
            # low). Our own frames are then heard and ignored.
            cv.Optional(CONF_RECEIVER_ALWAYS_ON, default=False): cv.boolean,
            # Experimental (unverified fields, see docs/protocol.md).
            # Report this sensor to the unit as its room temperature.
            cv.Optional(CONF_FOLLOW_ME_SENSOR): cv.use_id(sensor.Sensor),
            # Unit the follow-me sensor reports in. Taken from the sensor's
            # unit_of_measurement when it has one.
            cv.Optional(CONF_FOLLOW_ME_SENSOR_UNIT): cv.one_of("C", "F", upper=True),
            cv.Optional(
                CONF_FOLLOW_ME_INTERVAL, default="60s"
            ): cv.positive_time_period_milliseconds,
            # false: every command also clears the voice flag (no beep).
            cv.Optional(CONF_BEEPER, default=True): cv.boolean,
            # Status byte 24, in the unit's display unit (temperature_unit).
            cv.Optional(CONF_SOMATOSENSORY_TEMPERATURE): sensor.sensor_schema(
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_COMPRESSOR_FREQUENCY): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_FREQUENCY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_COMPRESSOR_FREQUENCY_SETTING): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_FREQUENCY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_COMPRESSOR_FREQUENCY_SEND): sensor.sensor_schema(
                unit_of_measurement=UNIT_HERTZ,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_FREQUENCY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_OUTDOOR_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_OUTDOOR_CONDENSER_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_COMPRESSOR_EXHAUST_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_TARGET_EXHAUST_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_INDOOR_PIPE_TEMPERATURE): sensor.sensor_schema(
                unit_of_measurement=UNIT_CELSIUS,
                icon=ICON_THERMOMETER,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_TEMPERATURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_HUMIDITY_SETPOINT): sensor.sensor_schema(
                unit_of_measurement=UNIT_PERCENT,
                icon=ICON_WATER_PERCENT,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_HUMIDITY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_HUMIDITY_STATUS): sensor.sensor_schema(
                unit_of_measurement=UNIT_PERCENT,
                icon=ICON_WATER_PERCENT,
                accuracy_decimals=0,
                device_class=DEVICE_CLASS_HUMIDITY,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_RE_PIN): pins.gpio_output_pin_schema,
            cv.Optional(CONF_DE_PIN): pins.gpio_output_pin_schema,
        }
    )
    .extend(uart.UART_DEVICE_SCHEMA)
    .extend(cv.polling_component_schema("5s"))
)


def _unit_from_uom(uom):
    uom = str(uom).strip().upper()
    if uom in ("°F", "F", "DEGF"):
        return "F"
    if uom in ("°C", "C", "DEGC"):
        return "C"
    return None


def _final_validate(config):
    if CONF_FOLLOW_ME_SENSOR not in config:
        return config
    if CONF_FOLLOW_ME_SENSOR_UNIT in config:
        return config
    full = fv.full_config.get()
    sensor_conf = full.get_config_for_path(
        full.get_path_for_id(config[CONF_FOLLOW_ME_SENSOR])[:-1]
    )
    uom = sensor_conf.get(CONF_UNIT_OF_MEASUREMENT)
    unit = _unit_from_uom(uom) if uom is not None else None
    if unit is None:
        raise cv.Invalid(
            f"Can't tell whether {config[CONF_FOLLOW_ME_SENSOR]} reports C or F "
            f"(unit_of_measurement: {uom!r}); set {CONF_FOLLOW_ME_SENSOR_UNIT}: C or F",
            path=[CONF_FOLLOW_ME_SENSOR],
        )
    # ESPHome ignores the return value of a final validator; to_code reads this.
    config[CONF_FOLLOW_ME_SENSOR_UNIT] = unit
    return config


FINAL_VALIDATE_SCHEMA = _final_validate


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await climate.register_climate(var, config)
    await uart.register_uart_device(var, config)

    cg.add(var.set_temperature_unit(config[CONF_TEMPERATURE_UNIT]))
    cg.add(var.set_combine_commands(config[CONF_COMBINE_COMMANDS]))
    cg.add(var.set_receiver_always_on(config[CONF_RECEIVER_ALWAYS_ON]))
    cg.add(var.set_beeper(config[CONF_BEEPER]))
    cg.add(var.set_follow_me_interval(config[CONF_FOLLOW_ME_INTERVAL]))

    if CONF_FOLLOW_ME_SENSOR in config:
        sens = await cg.get_variable(config[CONF_FOLLOW_ME_SENSOR])
        # Filled in by _final_validate when not given.
        fahrenheit = config.get(CONF_FOLLOW_ME_SENSOR_UNIT) == "F"
        cg.add(var.set_follow_me_sensor(sens, fahrenheit))
    if CONF_SOMATOSENSORY_TEMPERATURE in config:
        conf = config[CONF_SOMATOSENSORY_TEMPERATURE]
        if CONF_UNIT_OF_MEASUREMENT not in conf:
            conf = {
                **conf,
                CONF_UNIT_OF_MEASUREMENT: "°F"
                if config[CONF_TEMPERATURE_UNIT] == "F"
                else "°C",
            }
        sens = await sensor.new_sensor(conf)
        cg.add(var.set_somatosensory_temperature_sensor(sens))

    if CONF_COMPRESSOR_FREQUENCY in config:
        sens = await sensor.new_sensor(config[CONF_COMPRESSOR_FREQUENCY])
        cg.add(var.set_compressor_frequency_sensor(sens))
    if CONF_COMPRESSOR_FREQUENCY_SETTING in config:
        sens = await sensor.new_sensor(config[CONF_COMPRESSOR_FREQUENCY_SETTING])
        cg.add(var.set_compressor_frequency_setting_sensor(sens))
    if CONF_COMPRESSOR_FREQUENCY_SEND in config:
        sens = await sensor.new_sensor(config[CONF_COMPRESSOR_FREQUENCY_SEND])
        cg.add(var.set_compressor_frequency_send_sensor(sens))
    if CONF_OUTDOOR_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_OUTDOOR_TEMPERATURE])
        cg.add(var.set_outdoor_temperature_sensor(sens))
    if CONF_OUTDOOR_CONDENSER_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_OUTDOOR_CONDENSER_TEMPERATURE])
        cg.add(var.set_outdoor_condenser_temperature_sensor(sens))
    if CONF_COMPRESSOR_EXHAUST_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_COMPRESSOR_EXHAUST_TEMPERATURE])
        cg.add(var.set_compressor_exhaust_temperature_sensor(sens))
    if CONF_TARGET_EXHAUST_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_TARGET_EXHAUST_TEMPERATURE])
        cg.add(var.set_target_exhaust_temperature_sensor(sens))
    if CONF_INDOOR_PIPE_TEMPERATURE in config:
        sens = await sensor.new_sensor(config[CONF_INDOOR_PIPE_TEMPERATURE])
        cg.add(var.set_indoor_pipe_temperature_sensor(sens))
    if CONF_HUMIDITY_STATUS in config:
        sens = await sensor.new_sensor(config[CONF_HUMIDITY_STATUS])
        cg.add(var.set_indoor_humidity_status_sensor(sens))
    if CONF_HUMIDITY_SETPOINT in config:
        sens = await sensor.new_sensor(config[CONF_HUMIDITY_SETPOINT])
        cg.add(var.set_indoor_humidity_setting_sensor(sens))
    if CONF_RE_PIN in config:
        pin = await cg.gpio_pin_expression(config[CONF_RE_PIN])
        cg.add(var.set_re_pin(pin))
    if CONF_DE_PIN in config:
        pin = await cg.gpio_pin_expression(config[CONF_DE_PIN])
        cg.add(var.set_de_pin(pin))
