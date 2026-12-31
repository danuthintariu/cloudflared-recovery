"""Cloudflared Recovery constants."""
DOMAIN = "cloudflared_recovery"
VERSION = "2.1.2"
DEFAULTS = dict(interval=10, retry=30, reboot_hours=24, enabled=False,
                reboot_enabled=True, notifications=False, notify_service="", language="system")
APP_STATES = ("started", "stopped", "startup", "stopping", "error", "unknown")

DEFAULT_ENTITY_IDS = {
    "status": "sensor.cloudflared_recovery_status",
    "last_check": "sensor.cloudflared_recovery_last_check",
    "next_check": "sensor.cloudflared_recovery_next_check",
    "recovery_status": "sensor.cloudflared_recovery_state",
    "starts": "sensor.cloudflared_recovery_start_requests",
    "reboot": "sensor.cloudflared_recovery_host_reboot_requests",
    "host_internet": "binary_sensor.cloudflared_recovery_host_internet",
    "supervisor_internet": "binary_sensor.cloudflared_recovery_supervisor_internet",
    "enabled": "switch.cloudflared_recovery_enabled",
    "notifications": "switch.cloudflared_recovery_notifications",
    "refresh": "button.cloudflared_recovery_check_status",
    "notify": "button.cloudflared_recovery_test_notification",
}

