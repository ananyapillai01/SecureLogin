
import os


SECURE_COOKIE = os.getenv(
    "SECURE_COOKIE",
    "false",
).lower() == "true"
