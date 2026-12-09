"""System-state rules from sensor.py, without Home Assistant installed.

sensor.py imports Home Assistant at module level. These tests stub that
import surface, then call the real ``_system_state``.
"""

from __future__ import annotations

import sys
import types
import unittest
from dataclasses import dataclass
from pathlib import Path


def _install_homeassistant_stubs() -> None:
    try:
        import homeassistant  # noqa: F401
    except ImportError:
        pass
    else:
        return

    def ensure(name: str) -> types.ModuleType:
        if name not in sys.modules:
            sys.modules[name] = types.ModuleType(name)
        return sys.modules[name]

    class _Generic:
        def __class_getitem__(cls, item):  # noqa: ANN001, ANN204
            return cls

    class SensorEntity:
        pass

    class CoordinatorEntity(_Generic):
        pass

    class DataUpdateCoordinator(_Generic):
        pass

    @dataclass(frozen=True, kw_only=True)
    class SensorEntityDescription:
        key: str = ""
        name: str | None = None
        translation_key: str | None = None
        device_class: object = None
        options: list | None = None
        native_unit_of_measurement: str | None = None
        state_class: object = None
        suggested_display_precision: int | None = None

    class SensorDeviceClass:
        ENUM = "enum"
        BATTERY = "battery"
        VOLTAGE = "voltage"
        CURRENT = "current"
        POWER = "power"
        DURATION = "duration"

    class SensorStateClass:
        MEASUREMENT = "measurement"

    class UnitOfElectricPotential:
        VOLT = "V"

    class UnitOfElectricCurrent:
        AMPERE = "A"

    class UnitOfPower:
        WATT = "W"

    class UnitOfTime:
        MINUTES = "min"

    class Platform:
        SENSOR = "sensor"
        BINARY_SENSOR = "binary_sensor"

    def callback(fn):  # noqa: ANN001, ANN202
        return fn

    ensure("homeassistant")
    components = ensure("homeassistant.components")
    mqtt = ensure("homeassistant.components.mqtt")
    components.mqtt = mqtt
    sensor = ensure("homeassistant.components.sensor")
    sensor.SensorDeviceClass = SensorDeviceClass
    sensor.SensorEntity = SensorEntity
    sensor.SensorEntityDescription = SensorEntityDescription
    sensor.SensorStateClass = SensorStateClass

    config_entries = ensure("homeassistant.config_entries")
    config_entries.ConfigEntry = type("ConfigEntry", (), {})

    const = ensure("homeassistant.const")
    const.PERCENTAGE = "%"
    const.UnitOfElectricCurrent = UnitOfElectricCurrent
    const.UnitOfElectricPotential = UnitOfElectricPotential
    const.UnitOfPower = UnitOfPower
    const.UnitOfTime = UnitOfTime
    const.Platform = Platform

    core = ensure("homeassistant.core")
    core.HomeAssistant = type("HomeAssistant", (), {})
    core.callback = callback

    ensure("homeassistant.helpers")
    entity = ensure("homeassistant.helpers.entity")
    entity.DeviceInfo = dict
    platform = ensure("homeassistant.helpers.entity_platform")
    platform.AddEntitiesCallback = object
    coord = ensure("homeassistant.helpers.update_coordinator")
    coord.CoordinatorEntity = CoordinatorEntity
    coord.DataUpdateCoordinator = DataUpdateCoordinator
    coord.UpdateFailed = type("UpdateFailed", (Exception,), {})


_install_homeassistant_stubs()
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components"))

from waveshare_ups_hat_remote.sensor import DISCHARGE_CURRENT_MA, _system_state  # noqa: E402


def _state(battery_ma: int, vbus_mv: int, percent: int = 100) -> str:
    return _system_state(
        {
            "battery_percent": percent,
            "vbus_voltage": vbus_mv,
            "battery_current": battery_ma,
            "is_charging": False,
        }
    )


class TestSystemState(unittest.TestCase):
    def test_threshold_is_50_ma(self) -> None:
        self.assertEqual(DISCHARGE_CURRENT_MA, -50)

    def test_drift_with_adapter_present_stays_ok(self) -> None:
        # 19.7 V adapter. Observed drift is about -10 to -24 mA; -25 mA still stays ok.
        self.assertEqual(_state(-25, 19700), "ok")

    def test_discharge_with_adapter_present_is_on_battery(self) -> None:
        self.assertEqual(_state(-100, 19700), "on_battery")

    def test_adapter_absent_is_on_battery(self) -> None:
        self.assertEqual(_state(-180, 0, percent=80), "on_battery")

    def test_threshold_is_inclusive(self) -> None:
        self.assertEqual(_state(-49, 19700), "ok")
        self.assertEqual(_state(-50, 19700), "on_battery")


if __name__ == "__main__":
    unittest.main()
