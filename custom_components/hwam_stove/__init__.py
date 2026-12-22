"""Support for Hwam SmartControl stoves.

For more details about this component, please refer to the documentation at
https://github.com/mvn23/hwam_stove
"""

from asyncio import CancelledError
import logging

from homeassistant.config_entries import ConfigEntry, ConfigEntryNotReady
from homeassistant.const import CONF_HOST, CONF_ID, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
)

from pystove import Stove
from pystove.const import DATA_SAFETY_ALARMS

from .const import DATA_STOVES, DOMAIN, StoveDeviceIdentifier
from .coordinator import StoveCoordinator

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.DATETIME,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TIME,
]

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Set up the HWAM Stove component from a config entry."""
    if DOMAIN not in hass.data:
        hass.data[DOMAIN] = {DATA_STOVES: {}}

    ent_reg = er.async_get(hass)

    # Migrate devices to new identifiers
    if CONF_ID in config_entry.data:
        hub_id = config_entry.data[CONF_ID]
        dev_reg = dr.async_get(hass)
        for device_identifier in StoveDeviceIdentifier:
            if (
                device := dev_reg.async_get_device_by_identifier(
                    (DOMAIN, f"{hub_id}-{device_identifier}"),
                    config_entry.entry_id,
                )
            ) is not None:
                dev_reg.async_update_device(
                    device.id,
                    new_identifiers={
                        (DOMAIN, f"{config_entry.entry_id}-{device_identifier}"),
                    },
                )
        integration_entities = er.async_entries_for_config_entry(
            ent_reg, config_entry.entry_id
        )
        for entity in integration_entities:
            if entity.unique_id.startswith(f"{hub_id}-"):
                ent_reg.async_update_entity(
                    entity.entity_id,
                    new_unique_id=entity.unique_id.replace(
                        hub_id, config_entry.entry_id
                    ),
                )

    try:
        stove = await Stove.create(config_entry.data[CONF_HOST])
    except (CancelledError, TimeoutError) as e:
        raise ConfigEntryNotReady() from e

    entities_to_be_removed = []
    for entity_unique_id in (
        f"{config_entry.entry_id}-{DATA_SAFETY_ALARMS}_valve_fault",
        f"{config_entry.entry_id}-{DATA_SAFETY_ALARMS}_valve_disconnect",
        f"{config_entry.entry_id}-{DATA_SAFETY_ALARMS}_valve_calibration_error",
    ):
        entity_id = ent_reg.async_get_entity_id(
            Platform.BINARY_SENSOR, DOMAIN, entity_unique_id
        )
        ent = ent_reg.async_get(entity_id)
        if ent is not None:
            if ent.disabled:
                ent_reg.async_remove(ent.entity_id)
            else:
                entities_to_be_removed.append(ent)

    if entities_to_be_removed:
        ir.async_create_issue(
            hass,
            DOMAIN,
            "obsolete_entities",
            config_entry_id=config_entry.entry_id,
            is_fixable=True,
            severity=ir.IssueSeverity.WARNING,
            translation_key="obsolete_entities",
            translation_placeholders={
                "entities": "\n\t- "
                + "\n\t- ".join([ent.entity_id for ent in entities_to_be_removed])
            },
            data=entities_to_be_removed,
        )

    stove_hub = StoveCoordinator(hass, stove, config_entry)
    hass.data[DOMAIN][DATA_STOVES][config_entry.entry_id] = stove_hub

    await stove_hub.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(config_entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Unload the HWAM Stove component from a config entry."""

    if unload_ok := await hass.config_entries.async_unload_platforms(
        config_entry, PLATFORMS
    ):
        stove_hub = hass.data[DOMAIN][DATA_STOVES][config_entry.entry_id]
        await stove_hub.stove.destroy()

        hass.data[DOMAIN][DATA_STOVES].pop(config_entry.entry_id)
        if hass.data[DOMAIN][DATA_STOVES] == {}:
            hass.data[DOMAIN].pop(DATA_STOVES)
            # DATA_STOVES is the only key in hass.data[DOMAIN] at the moment...
            hass.data.pop(DOMAIN)

    return unload_ok
