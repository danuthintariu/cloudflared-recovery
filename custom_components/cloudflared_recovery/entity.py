"""Shared integration entity attributes."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DEFAULT_ENTITY_IDS, DOMAIN, VERSION


class RecoveryEntity(CoordinatorEntity):
    """Entity attached to the persistent Cloudflared Recovery device."""

    _attr_has_entity_name = True

    def __init__(self, entry, key, platform):
        super().__init__(entry.runtime_data)
        self.key = key
        self._attr_unique_id = entry.entry_id + "_" + key
        # A valid, English entity ID is a suggestion for new registrations.
        # Home Assistant keeps the entity ID of an existing unique ID and
        # resolves conflicts for multiple instances.
        self.entity_id = DEFAULT_ENTITY_IDS[key]
        self._attr_translation_key = key
        # The default uses Home Assistant's shared server language. An explicit
        # choice overrides only the original name, never a user's custom name.
        if (name := self.coordinator.entity_names.get(
            f"component.{DOMAIN}.entity.{platform}.{key}.name"
        )):
            self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Cloudflared Recovery", sw_version=VERSION)
