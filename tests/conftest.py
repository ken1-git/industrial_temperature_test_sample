import pytest
from temperature_controller import TemperatureController


@pytest.fixture
def controller():
    """Create a fresh controller for each test."""
    return TemperatureController(
        target_temperature=60.0,
        max_safe_temperature=80.0,
    )
