from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.const import EntityCategory
from .entity import RecoveryEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([InternetSensor(entry, key) for key in
                        ("host_internet", "supervisor_internet")])

class InternetSensor(RecoveryEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, entry, key):
        super().__init__(entry, key, "binary_sensor")

    @property
    def is_on(self):
        return self.coordinator.data.get(self.key)
