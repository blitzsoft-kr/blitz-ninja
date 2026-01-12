from config.secrets import secrets

env = secrets("DJANGO_ENV", default="local")

if env == "prod":
    from config.settings.prod import *  # noqa: F401, F403
else:
    from config.settings.local import *  # noqa: F401, F403
