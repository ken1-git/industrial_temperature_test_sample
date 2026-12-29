"""A small simulated industrial temperature controller.

This is the system under test (SUT). It does not communicate with real hardware.
A sensor object is supplied by the caller, which lets tests replace hardware
with a mock sensor.
"""
from dataclasses import dataclass
import math
from typing import Optional


@dataclass
class ControlResult:
    status: str
    heater_on: bool
    measured_temperature: Optional[float]
    message: str


class TemperatureController:
    def __init__(self, target_temperature: float = 60.0,
                 max_safe_temperature: float = 80.0):

        # 数値以外を拒否（boolも除外）
        if (isinstance(target_temperature, bool)
                or not isinstance(target_temperature, (int, float))):
            raise ValueError("target_temperature must be a number")

        if (isinstance(max_safe_temperature, bool)
                or not isinstance(max_safe_temperature, (int, float))):
            raise ValueError("max_safe_temperature must be a number")

        # NaN・無限大を拒否
        if not math.isfinite(target_temperature):
            raise ValueError("target_temperature must be finite")

        if not math.isfinite(max_safe_temperature):
            raise ValueError("max_safe_temperature must be finite")

        # 安全上限温度は目標温度より高くする
        if max_safe_temperature <= target_temperature:
            raise ValueError("max_safe_temperature must exceed target_temperature")

        self.target_temperature = target_temperature
        self.max_safe_temperature = max_safe_temperature

    def update(self, sensor) -> ControlResult:
        """Read the sensor and decide whether the heater should be on."""
        try:
            temperature = sensor.read_temperature()
        except Exception:
            return ControlResult(
                status="SENSOR_ERROR",
                heater_on=False,
                measured_temperature=None,
                message="センサーから温度を取得できません",
            )

        # Reject missing, non-numeric, NaN, and infinite readings.
        if (not isinstance(temperature, (int, float))
                or isinstance(temperature, bool)
                or not math.isfinite(temperature)):
            return ControlResult(
                status="INVALID_SENSOR_DATA",
                heater_on=False,
                measured_temperature=None,
                message="センサー値が不正です",
            )

        if temperature > self.max_safe_temperature:
            return ControlResult(
                status="OVERHEAT",
                heater_on=False,
                measured_temperature=float(temperature),
                message="上限温度を超えています",
            )

        if temperature < self.target_temperature:
            return ControlResult(
                status="HEATING",
                heater_on=True,
                measured_temperature=float(temperature),
                message="設定温度未満のため加熱します",
            )

        return ControlResult(
            status="TARGET_REACHED",
            heater_on=False,
            measured_temperature=float(temperature),
            message="設定温度に到達したため加熱を停止します",
        )
