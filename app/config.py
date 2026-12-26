"""Settings come from environment variables, so nothing is hard-coded."""
import os

PORT = int(os.getenv("PORT", "8000"))
# The pipeline sets this to the Git commit ID when it builds the Docker image.
APP_VERSION = os.getenv("APP_VERSION", "local")
