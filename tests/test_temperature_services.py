"""Regression tests at the Home Assistant temperature service boundary."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from homeassistant.const import MAJOR_VERSION, MINOR_VERSION
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.setup import async_setup_component
from homeassistant.util.unit_system import METRIC_SYSTEM, US_CUSTOMARY_SYSTEM

from custom_components.ovum_mira.climate import HeatingCircuitClimate
from custom_components.ovum_mira.ovum_mira_modbus import SwitchState
from custom_components.ovum_mira.water_heater import OvumHotWater


@pytest.mark.parametrize("fahrenheit", [False, True])
@pytest.mark.parametrize("domain", ["climate", "water_heater"])
async def test_temperature_service_and_state(hass, domain, fahrenheit, caplog):
    """HA must publish converted values and send native Celsius to OVUM."""
    hass.config.units = US_CUSTOMARY_SYSTEM if fahrenheit else METRIC_SYSTEM
    setter = AsyncMock()
    coordinator = MagicMock(spec=DataUpdateCoordinator)
    coordinator.hass = hass
    coordinator.last_update_success = True
    coordinator.async_add_listener.return_value = lambda: None
    coordinator.async_request_refresh = AsyncMock()
    coordinator.system = SimpleNamespace(
        async_ensure_login=AsyncMock(),
        hsm=SimpleNamespace(
            heating_circuit_1=SimpleNamespace(
                room_readings=SimpleNamespace(actual_room_temperature=20.0),
                settings=SimpleNamespace(
                    room_target_heating=22.0,
                    async_set_room_target_heating=setter,
                ),
            ),
            hot_water=SimpleNamespace(
                readings=SimpleNamespace(primary_temperature=40.0),
                settings=SimpleNamespace(
                    enabled=SwitchState.ON,
                    target_temperature=50,
                    async_set_target_temperature=setter,
                ),
            ),
        ),
    )
    if domain == "climate":
        entity = HeatingCircuitClimate(coordinator, "entry-id")
        current, target, maximum, step = 20, 22, 50, 0.5
        requested, native = (77, 25) if fahrenheit else (25, 25)
    else:
        entity = OvumHotWater(coordinator, "entry-id")
        current, target, maximum, step = 40, 50, 62, 1
        requested, native = (122, 50) if fahrenheit else (50, 50)

    assert await async_setup_component(hass, domain, {})
    from importlib import import_module

    component_module = import_module(f"homeassistant.components.{domain}")
    component = hass.data[component_module.DATA_COMPONENT]
    await component.async_add_entities([entity])
    await hass.async_block_till_done()

    state = hass.states.get(entity.entity_id)
    assert state is not None

    def displayed(value):
        return value * 1.8 + 32 if fahrenheit else value

    assert state.attributes["current_temperature"] == pytest.approx(displayed(current), abs=0.5)
    assert state.attributes["temperature"] == pytest.approx(displayed(target), abs=0.5)
    assert state.attributes["min_temp"] == pytest.approx(displayed(0), abs=0.5)
    assert state.attributes["max_temp"] == pytest.approx(displayed(maximum), abs=0.5)
    assert entity.target_temperature_step == step

    await hass.services.async_call(
        domain,
        "set_temperature",
        {"entity_id": entity.entity_id, "temperature": requested},
        blocking=True,
    )
    setter.assert_awaited_once_with(native)
    coordinator.async_request_refresh.assert_awaited_once()

    if (MAJOR_VERSION, MINOR_VERSION) >= (2026, 11):
        assert not any(
            "deprecat" in record.getMessage().lower()
            and "temperature" in record.getMessage().lower()
            and "ovum" in record.getMessage().lower()
            for record in caplog.records
        )
