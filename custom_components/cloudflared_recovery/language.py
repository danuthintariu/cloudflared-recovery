"""Select the language independently of a user's frontend profile."""
def effective_language(choice, server_language):
    """Resolve the supported notification language and an optional label override."""
    if choice in ("en", "ro"):
        return choice
    return "ro" if str(server_language).lower().startswith("ro") else "en"
