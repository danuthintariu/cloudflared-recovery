import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .const import DOMAIN, DEFAULTS
from .api import request

def select(choices):
    return selector.SelectSelector(selector.SelectSelectorConfig(
        options=[{"value": key, "label": label} for key, label in choices.items()],
        mode=selector.SelectSelectorMode.DROPDOWN))

def number(maximum, unit):
    return selector.NumberSelector(selector.NumberSelectorConfig(
        min=1, max=maximum, step=1, unit_of_measurement=unit,
        mode=selector.NumberSelectorMode.BOX))

def services(hass):
    return sorted("notify." + s for s in hass.services.async_services().get("notify", {}))

def schema(values, available):
    targets = {"": "—"}
    targets.update({s: s for s in available})
    if values["notify_service"]:
        targets.setdefault(values["notify_service"], values["notify_service"])
    return {
        vol.Required("interval", default=values["interval"]): number(1440, "min"),
        vol.Required("retry", default=values["retry"]): number(1440, "min"),
        vol.Required("reboot_hours", default=values["reboot_hours"]): number(168, "h"),
        vol.Required("enabled", default=values["enabled"]): bool,
        vol.Required("reboot_enabled", default=values["reboot_enabled"]): bool,
        vol.Required("notifications", default=values["notifications"]): bool,
        vol.Required("language", default=values["language"]): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=["system", "en", "ro"],
                translation_key="language",
                mode=selector.SelectSelectorMode.DROPDOWN)),
        vol.Required("notify_service", default=values["notify_service"]): select(targets),
    }

def normalized(data):
    return {k: int(v) if k in ("interval", "retry", "reboot_hours") else v
            for k, v in data.items()}

class CloudflaredConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        try:
            apps = (await request("/addons")).get("addons", [])
            choices = {a["slug"]: a["name"] for a in apps
                       if "cloudflared" in (a["slug"] + " " + a["name"]).lower()}
        except Exception:
            return self.async_abort(reason="cannot_connect")
        if not choices:
            return self.async_abort(reason="no_apps")
        available = services(self.hass)
        errors = {}
        values = {**DEFAULTS, **(user_input or {})}
        if user_input is not None:
            if user_input["notifications"] and user_input["notify_service"] not in available:
                errors["notify_service"] = "notification_required"
            elif user_input["slug"] not in choices:
                errors["slug"] = "invalid_app"
            else:
                await self.async_set_unique_id(user_input["slug"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Cloudflared Recovery", data=normalized(user_input))
        return self.async_show_form(step_id="user", errors=errors,
            data_schema=vol.Schema({
                vol.Required("slug", default=values.get("slug", next(iter(choices)))): select(choices),
                **schema(values, available)}))

    @staticmethod
    def async_get_options_flow(config_entry):
        return CloudflaredOptionsFlow()

class CloudflaredOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        values = {**DEFAULTS, **self.config_entry.data, **self.config_entry.options,
                  **(user_input or {})}
        available = services(self.hass)
        errors = {}
        if user_input is not None:
            if user_input["notifications"] and user_input["notify_service"] not in available:
                errors["notify_service"] = "notification_required"
            else:
                return self.async_create_entry(title="", data=normalized(user_input))
        return self.async_show_form(step_id="init", errors=errors,
            data_schema=vol.Schema(schema(values, available)))
