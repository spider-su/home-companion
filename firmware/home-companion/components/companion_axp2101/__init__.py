import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import i2c, sensor, text_sensor
from esphome.const import CONF_ID

DEPENDENCIES = ["i2c"]
AUTO_LOAD = ["sensor", "text_sensor"]

Battery = cg.esphome_ns.namespace("companion_axp2101").class_(
    "Battery", cg.PollingComponent, i2c.I2CDevice
)

CONFIG_SCHEMA = (
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(Battery),
            cv.Required("battery_level"): sensor.sensor_schema(
                unit_of_measurement="%", accuracy_decimals=0,
                device_class="battery", state_class="measurement",
            ),
            cv.Required("charging_state"): text_sensor.text_sensor_schema(),
        }
    )
    .extend(cv.polling_component_schema("30s"))
    .extend(i2c.i2c_device_schema(0x34))
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await i2c.register_i2c_device(var, config)
    cg.add(var.set_level(await sensor.new_sensor(config["battery_level"])))
    cg.add(var.set_charge(await text_sensor.new_text_sensor(config["charging_state"])))
