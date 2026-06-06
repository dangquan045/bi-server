import os


def str_to_bool(s):
    return s.lower() in ['true', '1', 't', 'y', 'yes']

# Use env var for feature flags now until we have a better feature flag system
def is_signoz_enabled() -> bool:
    return str_to_bool(os.environ.get("SIGNOZ_ENABLED", "false"))

def is_sentry_enabled() -> bool:
    return str_to_bool(os.environ.get("SENTRY_ENABLED", "false"))
