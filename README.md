[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.3%2B-41BDF5?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Custom-41BDF5)](https://hacs.xyz/)
[![Release](https://img.shields.io/github/v/release/danuthintariu/cloudflared-recovery)](https://github.com/danuthintariu/cloudflared-recovery/releases)
[![License](https://img.shields.io/github/license/danuthintariu/cloudflared-recovery)](LICENSE)
[![Validation](https://github.com/danuthintariu/cloudflared-recovery/actions/workflows/validate.yml/badge.svg)](https://github.com/danuthintariu/cloudflared-recovery/actions/workflows/validate.yml)
[![Stars](https://img.shields.io/github/stars/danuthintariu/cloudflared-recovery)](https://github.com/danuthintariu/cloudflared-recovery/stargazers)
[![Changelog](https://img.shields.io/badge/Changelog-View-007ec6?logo=github&logoColor=white)](CHANGELOG.md)

# Cloudflared Recovery

Cloudflared Recovery improves the reliability of remote access through Cloudflare Tunnel by monitoring the Cloudflared application, checking internet connectivity, and automatically recovering a stopped application.

It includes configurable recovery intervals, host restart protection, diagnostic sensors, and optional recovery notifications, all managed directly through the Home Assistant interface.

[![Open in Home Assistant](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=danuthintariu&repository=cloudflared-recovery&category=integration)

## Installation

Requires Home Assistant **2026.3 or later**, Supervisor and an installed Cloudflared app.

- **Marketplace:** add the repository as a custom integration, install it, then add Cloudflared Recovery in Settings → Devices & services.
- **Manual:** copy only `custom_components/cloudflared_recovery` into your HA `custom_components` folder, restart HA and add the integration.

Keep the existing integration entry when updating to preserve its settings and entity IDs. Disable any previous YAML recovery automation.

## Sensors

These English IDs are the suggested defaults for new installations. Existing entity IDs and custom names are preserved. Home Assistant may append a suffix to avoid conflicts.

| Entity | Default Entity ID | Description |
| --- | --- | --- |
| Cloudflared application status | `sensor.cloudflared_recovery_status` | Current app state reported by Supervisor. |
| Host internet | `binary_sensor.cloudflared_recovery_host_internet` | Whether the host reports internet connectivity. |
| Supervisor internet | `binary_sensor.cloudflared_recovery_supervisor_internet` | Whether Supervisor reports internet connectivity. |
| Last status check | `sensor.cloudflared_recovery_last_check` | Time of the last successful check. |
| Estimated next check | `sensor.cloudflared_recovery_next_check` | Estimated time of the next scheduled check. |
| Recovery status | `sensor.cloudflared_recovery_state` | Current recovery state or reason for waiting. |
| Start requests in current incident | `sensor.cloudflared_recovery_start_requests` | Number of start requests issued during the current incident. |
| Host reboot requests in current incident | `sensor.cloudflared_recovery_host_reboot_requests` | Number of host reboot requests issued during the current incident (0 or 1). |

## Controls

| Entity | Default Entity ID | Description |
| --- | --- | --- |
| Automatic recovery | `switch.cloudflared_recovery_enabled` | Enable or disable recovery. |
| Recovery notifications | `switch.cloudflared_recovery_notifications` | Enable or disable incident reports. |
| Check Cloudflared status | `button.cloudflared_recovery_check_status` | Refresh immediately, applying normal recovery safeguards. |
| Send test notification | `button.cloudflared_recovery_test_notification` | Test the selected notification service without initiating recovery. |

## Configuration

| Option | Default | Description |
| --- | --- | --- |
| Check interval | 10 min | Frequency of Supervisor checks. |
| Start retry interval | 30 min | Wait before a start attempt and between attempts. |
| Host reboot delay | 24 h | Delay before a single host reboot may be requested. |
| Automatic recovery | Off | Allow recovery actions. |
| Allow host reboot | On | Permit one reboot per incident when recovery is enabled. |
| Recovery notifications | Off | Send an incident report upon recovery. |
| Notification service | None | Destination for reports and tests. |
| Entity and notification language | System | Follow server language, English or Romanian. |

## How recovery works

1. Cloudflared is checked at the configured interval.
2. If the app is stopped and host internet is confirmed, a start is requested after the retry interval.
3. If the host has no confirmed internet, recovery waits.
4. After the configured period of observed continuous failure with internet, one host reboot may be requested if permitted.
5. On recovery, an optional notification reports the duration and number of requests.

The host reboot restarts the **entire Home Assistant host**. Disable automatic recovery for intentional maintenance. A running app does not prove that the tunnel or public hostname is reachable.
