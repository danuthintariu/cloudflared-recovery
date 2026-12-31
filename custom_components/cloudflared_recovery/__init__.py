import logging
import time
from datetime import timedelta
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers.storage import Store
from homeassistant.helpers.translation import async_get_translations
from .const import DOMAIN, DEFAULTS, APP_STATES
from .language import effective_language
from .api import request
from .recovery import advance, status

_LOG = logging.getLogger(__name__)
PLATFORMS = ["sensor", "binary_sensor", "button", "switch"]

async def async_setup_entry(hass, entry):
    options = {**DEFAULTS, **entry.data, **entry.options}
    store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
    record = await store.async_load() or {}
    if record:
        record["online_since"] = 0

    def current_options():
        return {**DEFAULTS, **entry.data, **entry.options}

    async def notify(message, force=False):
        opts = current_options()
        if not opts["notifications"] and not force:
            return
        service = opts["notify_service"]
        if not service.startswith("notify.") or not hass.services.has_service("notify", service[7:]):
            if force:
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="notification_required")
            _LOG.warning("Notification service not available")
            return
        await hass.services.async_call("notify", service[7:],
            {"title": "Cloudflared Recovery", "message": message}, blocking=True)

    def romanian():
        return effective_language(current_options()["language"], hass.config.language) == "ro"

    async def read():
        nonlocal record
        try:
            app = await request("/addons/" + entry.data["slug"] + "/info")
            network = await request("/network/info")
        except Exception as err:
            if record:
                record.update(online_since=0, offline=True)
                await store.async_save(record)
            raise UpdateFailed(str(err)) from err
        now = int(time.time())
        opts = current_options()
        state = app.get("state", "unknown")
        if state not in APP_STATES:
            state = "unknown"
        online = network.get("host_internet")
        old = record
        record, action = advance(old, now, state, online, opts)
        if record != old:
            await store.async_save(record)
        try:
            if action == "start":
                await request("/addons/" + entry.data["slug"] + "/start", "POST")
            elif action == "reboot":
                await request("/host/reboot", "POST")
            elif action == "recovered":
                minutes = (now - old["start"]) // 60
                if romanian():
                    message = (f"✅ Cloudflared repornit\n"
                        f"Motiv: aplicația era oprită\n"
                        f"Durată: {minutes} min\n"
                        f"Încercări de pornire: {old['starts']}\n"
                        f"Reporniri solicitate: {old['reboot']}\n"
                        f"Internet neconfirmat: {'Da' if old.get('offline') else 'Nu'}")
                else:
                    message = (f"✅ Cloudflared running\n"
                        f"Reason: app was stopped\n"
                        f"Duration: {minutes} min\n"
                        f"Start requests: {old['starts']}\n"
                        f"Host reboot requests: {old['reboot']}\n"
                        f"Internet unconfirmed: {'Yes' if old.get('offline') else 'No'}")
                await notify(message)
        except Exception:
            _LOG.exception("Recovery or notification request failed")
        return {"state": state, "host_internet": online,
                "supervisor_internet": network.get("supervisor_internet"),
                "checked_at": now, "last_check": now,
                "next_check": int(time.time()) + opts["interval"] * 60,
                "incident": bool(record), "starts": record.get("starts", 0),
                "reboot": record.get("reboot", 0), "enabled": opts["enabled"],
                "recovery_status": status(state, online, record, action, opts)}

    coordinator = DataUpdateCoordinator(hass, _LOG, name=DOMAIN,
        update_method=read, update_interval=timedelta(minutes=options["interval"]))

    async def test_notification():
        data = coordinator.data or {}
        if romanian():
            message = (f"🧪 Test manual\nCloudflared: {data.get('state', 'unknown')}\n"
                f"Internet: {'Disponibil' if data.get('host_internet') is True else 'Neconfirmat'}\n"
                f"Încercări de pornire: {data.get('starts', 0)}\n"
                f"Reporniri solicitate: {data.get('reboot', 0)}")
        else:
            message = (f"🧪 Manual test\nCloudflared: {data.get('state', 'unknown')}\n"
                f"Internet: {'Available' if data.get('host_internet') is True else 'Unconfirmed'}\n"
                f"Start requests: {data.get('starts', 0)}\n"
                f"Host reboot requests: {data.get('reboot', 0)}")
        await notify(message, True)

    coordinator.test_notification = test_notification
    coordinator.entity_names = {}
    if options["language"] in ("en", "ro"):
        coordinator.entity_names = await async_get_translations(
            hass, options["language"], "entity", integrations={DOMAIN})
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_reload))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

async def async_remove_entry(hass, entry):
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
