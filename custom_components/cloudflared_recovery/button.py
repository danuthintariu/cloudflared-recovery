from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from .entity import RecoveryEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Control(entry, key) for key in ("refresh", "notify")])

class Control(RecoveryEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.CONFIG
    def __init__(self, entry, key):
        super().__init__(entry, key, "button")

    @property
    def available(self):
        return True

    async def async_press(self):
        if self.key == "refresh":
            await self.coordinator.async_request_refresh()
        else:
            await self.coordinator.test_notification()
