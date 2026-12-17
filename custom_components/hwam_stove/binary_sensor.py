"""Support for HWAM Stove binary sensors.

For more details about this platform, please refer to the documentation at
https://github.com/mvn23/hwam_stove
"""

from dataclasses import dataclass
import logging

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

import pystove.const as sc

from .const import DATA_STOVES, DOMAIN, StoveDeviceIdentifier
from .entity import HWAMStoveCoordinatorEntity, HWAMStoveEntityDescription


@dataclass(frozen=True, kw_only=True)
class HWAMStoveBinarySensorEntityDescription(
    BinarySensorEntityDescription,
    HWAMStoveEntityDescription,
):
    """Describes a hwam_stove binary_sensor entity."""


@dataclass(frozen=True, kw_only=True)
class HWAMStoveBinarySensorFlagEntityDescription(
    HWAMStoveBinarySensorEntityDescription,
):
    """Describes a hwam_stove binary_sensor entity derived from an alarm flag."""

    value_source_key: str
    alarm_flag: sc.SafetyAlarm | sc.MaintenanceAlarm | None


BINARY_SENSOR_DESCRIPTIONS = [
    HWAMStoveBinarySensorEntityDescription(
        key=sc.DATA_REFILL_ALARM,
        translation_key="refill_alarm",
        device_identifier=StoveDeviceIdentifier.STOVE,
        icon="mdi:bell-ring",
    ),
    HWAMStoveBinarySensorEntityDescription(
        key=sc.DATA_DOOR_OPEN,
        translation_key="door_status",
        device_identifier=StoveDeviceIdentifier.STOVE,
        device_class=BinarySensorDeviceClass.DOOR,
    ),
]

BINARY_SENSOR_FLAG_DESCRIPTIONS = [
    # General (any) maintenance alarm
    HWAMStoveBinarySensorFlagEntityDescription(
        key=sc.DATA_MAINTENANCE_ALARMS,
        translation_key="maintenance_alarms",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=None,
    ),
    # Stove Backup Battery Low
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_MAINTENANCE_ALARMS}_backup_battery_low",
        translation_key="maintenance_alarms_backup_battery_low",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.BATTERY,
        alarm_flag=sc.MaintenanceAlarm.BACKUP_BATTERY_LOW,
    ),
    # O2 Sensor Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_MAINTENANCE_ALARMS}_o2_sensor_fault",
        translation_key="maintenance_alarms_o2_sensor_fault",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.MaintenanceAlarm.O2_SENSOR_FAULT,
    ),
    # O2 Sensor Offset
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_MAINTENANCE_ALARMS}_o2_sensor_offset",
        translation_key="maintenance_alarms_o2_sensor_offset",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.MaintenanceAlarm.O2_SENSOR_OFFSET,
    ),
    # Stove Temperature Sensor Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_MAINTENANCE_ALARMS}_stove_temp_sensor_fault",
        translation_key="maintenance_alarms_stove_temp_sensor_fault",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.MaintenanceAlarm.STOVE_TEMP_SENSOR_FAULT,
    ),
    # Room Temperature Sensor Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_MAINTENANCE_ALARMS}_room_temp_sensor_fault",
        translation_key="maintenance_alarms_room_temp_sensor_fault",
        device_identifier=StoveDeviceIdentifier.REMOTE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.MaintenanceAlarm.ROOM_TEMP_SENSOR_FAULT,
    ),
    # Communication Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_MAINTENANCE_ALARMS}_communication_fault",
        translation_key="maintenance_alarms_communication_fault",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.MaintenanceAlarm.COMM_FAULT,
    ),
    # Room Temperature Sensor Battery Low
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_MAINTENANCE_ALARMS}_room_temp_sensor_battery_low",
        translation_key="maintenance_alarms_room_temp_sensor_battery_low",
        device_identifier=StoveDeviceIdentifier.REMOTE,
        value_source_key=sc.DATA_MAINTENANCE_ALARMS,
        device_class=BinarySensorDeviceClass.BATTERY,
        alarm_flag=sc.MaintenanceAlarm.ROOM_TEMP_SENSOR_BATTERY_LOW,
    ),
    # General (any) safety alarm
    HWAMStoveBinarySensorFlagEntityDescription(
        key=sc.DATA_SAFETY_ALARMS,
        translation_key="safety_alarms",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=None,
    ),
    # Valve 1 Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_1_fault",
        translation_key="safety_alarms_valve_n_fault",
        translation_placeholders={"valve_number": "1"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_1_FAULT,
    ),
    # Valve 2 Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_2_fault",
        translation_key="safety_alarms_valve_n_fault",
        translation_placeholders={"valve_number": "2"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_2_FAULT,
    ),
    # Valve 3 Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_3_fault",
        translation_key="safety_alarms_valve_n_fault",
        translation_placeholders={"valve_number": "3"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_3_FAULT,
    ),
    # Bad Configuration
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_bad_configuration",
        translation_key="safety_alarms_bad_configuration",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.BAD_CONFIGURATION,
    ),
    # Valve 1 Disconnect
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_1_disconnect",
        translation_key="safety_alarms_valve_n_disconnect",
        translation_placeholders={"valve_number": "1"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_1_DISCONNECTED,
    ),
    # Valve 2 Disconnect
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_2_disconnect",
        translation_key="safety_alarms_valve_n_disconnect",
        translation_placeholders={"valve_number": "2"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_2_DISCONNECTED,
    ),
    # Valve 3 Disconnect
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_3_disconnect",
        translation_key="safety_alarms_valve_n_disconnect",
        translation_placeholders={"valve_number": "3"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_3_DISCONNECTED,
    ),
    # Valve 1 Calibration Error
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_1_calibration_error",
        translation_key="safety_alarms_valve_n_calibration_error",
        translation_placeholders={"valve_number": "1"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_1_CALIBRATION_ERROR,
    ),
    # Valve 2 Calibration Error
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_2_calibration_error",
        translation_key="safety_alarms_valve_n_calibration_error",
        translation_placeholders={"valve_number": "2"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_2_CALIBRATION_ERROR,
    ),
    # Valve 3 Calibration Error
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_valve_3_calibration_error",
        translation_key="safety_alarms_valve_n_calibration_error",
        translation_placeholders={"valve_number": "3"},
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.VALVE_3_CALIBRATION_ERROR,
    ),
    # Overheating
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_stove_overheat",
        translation_key="safety_alarms_stove_overheat",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.HEAT,
        alarm_flag=sc.SafetyAlarm.CHIMNEY_OVERHEAT,
    ),
    # Door Open Too Long
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_door_open_too_long",
        translation_key="safety_alarms_door_open_too_long",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.DOOR,
        alarm_flag=sc.SafetyAlarm.DOOR_OPEN_TOO_LONG,
    ),
    # Manual Safety Alarm
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_manual_safety_alarm",
        translation_key="safety_alarms_manual_safety_alarm",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.MANUAL_SAFETY_ALARM,
    ),
    # Stove Sensor Fault
    HWAMStoveBinarySensorFlagEntityDescription(
        key=f"{sc.DATA_SAFETY_ALARMS}_stove_sensor_fault",
        translation_key="safety_alarms_stove_sensor_fault",
        device_identifier=StoveDeviceIdentifier.STOVE,
        value_source_key=sc.DATA_SAFETY_ALARMS,
        device_class=BinarySensorDeviceClass.PROBLEM,
        alarm_flag=sc.SafetyAlarm.STOVE_SENSOR_FAULT,
    ),
]

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the HWAM Stove binary sensors."""
    stove_hub = hass.data[DOMAIN][DATA_STOVES][config_entry.entry_id]
    async_add_entities(
        HwamStoveBinarySensor(
            stove_hub,
            entity_description,
        )
        for entity_description in BINARY_SENSOR_DESCRIPTIONS
    )
    async_add_entities(
        HwamStoveAlarmSensor(stove_hub, entity_description)
        for entity_description in BINARY_SENSOR_FLAG_DESCRIPTIONS
    )


class HwamStoveBinarySensor(HWAMStoveCoordinatorEntity, BinarySensorEntity):
    """Representation of a HWAM Stove binary sensor."""

    entity_category = EntityCategory.DIAGNOSTIC
    entity_description: HWAMStoveBinarySensorEntityDescription

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle status updates from the coordinator."""
        self._attr_is_on = bool(self.coordinator.data[self.entity_description.key])
        self.async_write_ha_state()


class HwamStoveAlarmSensor(HWAMStoveCoordinatorEntity, BinarySensorEntity):
    """Representation of a HWAM Stove Alarm binary sensor."""

    entity_category = EntityCategory.DIAGNOSTIC
    entity_description: HWAMStoveBinarySensorFlagEntityDescription

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle status updates from the component."""
        self._attr_is_on = (
            (
                self.entity_description.alarm_flag
                in self.coordinator.data[self.entity_description.value_source_key]
            )
            if self.entity_description.alarm_flag is not None
            else (self.coordinator.data[self.entity_description.value_source_key] != 0)
        )
        self.async_write_ha_state()
