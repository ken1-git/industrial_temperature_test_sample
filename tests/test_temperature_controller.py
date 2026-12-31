from unittest.mock import Mock

import pytest

from temperature_controller import TemperatureController


@pytest.mark.parametrize(
    ("temperature", "expected_status", "expected_heater"),
    [
        (20.0, "HEATING", True),          # well below target
        (59.9, "HEATING", True),          # just below target
        (60.0, "TARGET_REACHED", False),  # exactly at target
        (60.1, "TARGET_REACHED", False),  # above target
        (80.0, "TARGET_REACHED", False),  # exactly at safety limit
    ],
)
def test_normal_values(
    controller, temperature, expected_status, expected_heater
):
    # Arrange: prepare a fake sensor instead of using real hardware.
    sensor = Mock()
    sensor.read_temperature.return_value = temperature

    # Act: execute the behavior being tested.
    result = controller.update(sensor)

    # Assert: verify the externally observable result.
    assert result.status == expected_status
    assert result.heater_on is expected_heater
    assert result.measured_temperature == temperature
    sensor.read_temperature.assert_called_once_with()


def test_exceeds_safety_limit(controller):
    sensor = Mock()
    sensor.read_temperature.return_value = 80.1

    result = controller.update(sensor)

    assert result.status == "OVERHEAT"
    assert result.heater_on is False
    assert result.measured_temperature == 80.1


@pytest.mark.parametrize("bad_value", [None, "60", float("nan"), float("inf"), True])
def test_invalid_sensor(controller, bad_value):
    sensor = Mock()
    sensor.read_temperature.return_value = bad_value

    result = controller.update(sensor)

    assert result.status == "INVALID_SENSOR_DATA"
    assert result.heater_on is False
    assert result.measured_temperature is None


def test_sensor_exception(controller):
    sensor = Mock()
    sensor.read_temperature.side_effect = OSError("sensor disconnected")

    result = controller.update(sensor)

    assert result.status == "SENSOR_ERROR"
    assert result.heater_on is False
    assert result.measured_temperature is None


def test_matches_safety_limit():
    with pytest.raises(ValueError, match="must exceed"):
        TemperatureController(
            target_temperature=80.0,
            max_safe_temperature=80.0,
        )


def test_lower_safety_limit():
    target = 60.0
    safety_limit = 59.9

    with pytest.raises(ValueError):
        TemperatureController(
            target_temperature=target,
            max_safe_temperature=safety_limit,
        )


def test_negative_infinity_sensor(controller):
    sensor = Mock()
    sensor.read_temperature.return_value = float("-inf")

    result = controller.update(sensor)

    assert result.status == "INVALID_SENSOR_DATA"
    assert result.heater_on is False
    assert result.measured_temperature is None


def test_recovery_error_heating(controller):
    sensor = Mock()
    sensor.read_temperature.return_value = 80.1

    result = controller.update(sensor)

    assert result.status == "OVERHEAT"
    assert result.heater_on is False
    assert result.measured_temperature == 80.1

    sensor.read_temperature.return_value = 55.0

    result = controller.update(sensor)

    assert result.status == "HEATING"
    assert result.heater_on is True


def test_recovery_error_reading_failure(controller):
    sensor = Mock()
    sensor.read_temperature.side_effect = OSError("sensor disconnected")

    result = controller.update(sensor)

    assert result.status == "SENSOR_ERROR"
    assert result.heater_on is False
    assert result.measured_temperature is None

    sensor.read_temperature.side_effect = None
    sensor.read_temperature.return_value = 55.0

    result = controller.update(sensor)

    assert result.status == "HEATING"
    assert result.heater_on is True


def test_not_number():
    target = "60"
    safety_limit = 80.0

    # 実行・確認：初期化時にValueErrrorが発生すること
    with pytest.raises(ValueError):
        TemperatureController(
            target_temperature=target,
            max_safe_temperature=safety_limit,
        )

def test_NaN():
    target = float("nan")
    safety_limit = 80.0

    # 実行・確認：初期化時にValueErrrorが発生すること
    with pytest.raises(ValueError):
        TemperatureController(
            target_temperature=target,
            max_safe_temperature=safety_limit,
        )


def test_limit_is_infinity():
    target = 60.0
    safety_limit = float("inf")

    # 実行・確認：初期化時にValueErrrorが発生すること
    with pytest.raises(ValueError):
        TemperatureController(
            target_temperature=target,
            max_safe_temperature=safety_limit,
        )