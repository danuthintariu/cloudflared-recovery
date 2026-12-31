from datetime import datetime, timezone
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.const import EntityCategory
from .entity import RecoveryEntity
from .const import APP_STATES

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Status(entry)] + [
        Diagnostic(entry, key) for key in
        ("last_check", "next_check", "recovery_status", "starts", "reboot")])

class Status(RecoveryEntity, SensorEntity):
    _attr_icon = "mdi:cloud"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(APP_STATES)
    def __init__(self, entry):
        super().__init__(entry, "status", "sensor")

    @property
    def native_value(self):
        return self.coordinator.data["state"]

    @property
    def extra_state_attributes(self):
        return dict(self.coordinator.data)

class Diagnostic(RecoveryEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, entry, key):
        super().__init__(entry, key, "sensor")
        if key in ("last_check", "next_check"):
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        elif key == "recovery_status":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = ["healthy", "disabled", "waiting_internet",
                "waiting_retry", "start_requested", "reboot_requested",
                "unknown", "reboot_limit"]

    @property
    def native_value(self):
        value = self.coordinator.data.get(self.key)
        if self.key in ("last_check", "next_check") and value is not None:
            return datetime.fromtimestamp(value, timezone.utc)
        return value
