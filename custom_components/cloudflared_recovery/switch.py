from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError
from .const import DEFAULTS
from .entity import RecoveryEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([OptionSwitch(entry, key) for key in ("enabled", "notifications")])

class OptionSwitch(RecoveryEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, entry, key):
        super().__init__(entry, key, "switch")
        self.entry = entry

    @property
    def available(self):
        return True

    @property
    def is_on(self):
        return bool({**DEFAULTS, **self.entry.data, **self.entry.options}[self.key])

    async def _change(self, value):
        if self.key == "notifications" and value:
            service = {**DEFAULTS, **self.entry.data, **self.entry.options}["notify_service"]
            if not service.startswith("notify.") or not self.hass.services.has_service("notify", service[7:]):
                raise HomeAssistantError(translation_domain="cloudflared_recovery",
                                         translation_key="notification_required")
        self.hass.config_entries.async_update_entry(
            self.entry, options={**self.entry.options, self.key: value})
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs):
        await self._change(True)

    async def async_turn_off(self, **kwargs):
        await self._change(False)
