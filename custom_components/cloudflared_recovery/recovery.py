"""Recovery state machine independent of Home Assistant; times are seconds."""
def advance(old, now, state, online, options):
    if state == "started" and online is True:
        return {}, "recovered" if old else None
    if not old and state != "stopped":
        return {}, None
    r = dict(old or {"start": now, "starts": 0, "reboot": 0, "last_try": 0})
    eligible = state == "stopped" and online is True and options["enabled"]
    gap = now - r.get("last_check", 0)
    since = (r.get("online_since") or now) if eligible and 0 <= gap <= options["interval"] * 60 + 120 else now if eligible else 0
    r.update(online_since=since, last_check=now,
             offline=r.get("offline", False) or online is not True)
    action = None
    if eligible and options["reboot_enabled"] and not r["reboot"] and now - since >= options["reboot_hours"] * 3600:
        r.update(reboot=1, last_try=now)
        action = "reboot"
    elif eligible and now - max(since, r["last_try"]) >= options["retry"] * 60:
        r.update(starts=r["starts"] + 1, last_try=now)
        action = "start"
    return r, action

def status(state, online, record, action, options):
    if state == "started" and online is True:
        return "healthy"
    if not options["enabled"]:
        return "disabled"
    if online is not True:
        return "waiting_internet"
    if state != "stopped":
        return "unknown"
    if action == "start":
        return "start_requested"
    if action == "reboot":
        return "reboot_requested"
    if record.get("reboot"):
        return "reboot_limit"
    return "waiting_retry"

