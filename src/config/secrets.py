"""
Secret loader with AWS Parameter Store support and .env fallback.

Priority order:
1. AWS Parameter Store (if AWS_PARAM_PREFIX is set)
2. Environment variables
3. .env.{DJANGO_ENV} file (e.g., .env.prod, .env.local)
4. .env file

Usage:
    from config.secrets import secrets

    SECRET_KEY = secrets("SECRET_KEY")
    DEBUG = secrets.bool("DEBUG", default=False)
    PORT = secrets.int("PORT", default=8000)
    ALLOWED_HOSTS = secrets.list("ALLOWED_HOSTS", default=[])
"""

import os
from pathlib import Path
from typing import Any

# Base directory (src/)
BASE_DIR = Path(__file__).resolve().parent.parent


class SecretLoader:
    """
    Loads secrets from AWS Parameter Store with .env fallback.
    """

    def __init__(self):
        self._env_loaded = False
        self._param_store_cache: dict[str, str] = {}
        self._param_store_available: bool | None = None

    def _load_env_files(self) -> None:
        """Load .env files in priority order (lower priority first)."""
        if self._env_loaded:
            return

        stage = os.environ.get("DJANGO_ENV", "local")
        project_root = BASE_DIR.parent

        # Load in reverse priority order (so higher priority overwrites)
        env_files = [
            project_root / ".env",
            project_root / f".env.{stage}",
        ]

        for env_file in env_files:
            if env_file.exists():
                self._load_env_file(env_file)

        self._env_loaded = True

    def _load_env_file(self, path: Path) -> None:
        """Parse and load a single .env file."""
        with open(path) as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if not line or line.startswith("#"):
                    continue
                # Parse KEY=value
                if "=" in line:
                    key, _, value = line.partition("=")
                    key = key.strip()
                    value = value.strip()
                    # Remove quotes if present
                    if value and value[0] in ("'", '"') and value[-1] == value[0]:
                        value = value[1:-1]
                    # Only set if not already in environment
                    if key not in os.environ:
                        os.environ[key] = value

    def _init_param_store(self) -> bool:
        """Initialize AWS Parameter Store client if configured."""
        if self._param_store_available is not None:
            return self._param_store_available

        prefix = os.environ.get("AWS_PARAM_PREFIX")
        if not prefix:
            self._param_store_available = False
            return False

        try:
            import boto3
            from botocore.exceptions import BotoCoreError, ClientError

            region = os.environ.get("AWS_REGION", os.environ.get("AWS_DEFAULT_REGION", "ap-northeast-2"))
            self._ssm_client = boto3.client("ssm", region_name=region)
            self._param_prefix = prefix.rstrip("/")
            self._param_store_available = True
            self._load_all_parameters()
            return True
        except (ImportError, BotoCoreError, ClientError) as e:
            print(f"[secrets] Parameter Store unavailable: {e}")
            self._param_store_available = False
            return False

    def _load_all_parameters(self) -> None:
        """Load all parameters under the prefix at once (more efficient)."""
        from botocore.exceptions import ClientError

        try:
            paginator = self._ssm_client.get_paginator("get_parameters_by_path")
            for page in paginator.paginate(
                Path=self._param_prefix,
                Recursive=True,
                WithDecryption=True,
            ):
                for param in page.get("Parameters", []):
                    # Extract key name from full path
                    # e.g., /blitzninja/prod/SECRET_KEY -> SECRET_KEY
                    name = param["Name"]
                    key = name.split("/")[-1]
                    self._param_store_cache[key] = param["Value"]
        except ClientError as e:
            print(f"[secrets] Failed to load parameters: {e}")

    def _get_from_param_store(self, key: str) -> str | None:
        """Get a single value from Parameter Store cache."""
        if not self._init_param_store():
            return None
        return self._param_store_cache.get(key)

    def __call__(
        self,
        key: str,
        default: Any = None,
        cast: type | None = None,
    ) -> Any:
        """
        Get a secret value.

        Args:
            key: The secret key name
            default: Default value if not found
            cast: Type to cast the value to (str, int, bool, list)

        Returns:
            The secret value, cast to the specified type
        """
        # Load .env files first (for AWS credentials if needed)
        self._load_env_files()

        # Try Parameter Store first
        value = self._get_from_param_store(key)

        # Fall back to environment variable
        if value is None:
            value = os.environ.get(key)

        # Use default if not found
        if value is None:
            if default is None and cast is not None:
                raise ValueError(f"Secret '{key}' not found and no default provided")
            return default

        # Cast the value
        if cast is None:
            return value
        return self._cast(value, cast)

    def _cast(self, value: str, cast: type) -> Any:
        """Cast a string value to the specified type."""
        if cast is bool:
            return value.lower() in ("true", "1", "yes", "on")
        if cast is int:
            return int(value)
        if cast is float:
            return float(value)
        if cast is list:
            return [v.strip() for v in value.split(",") if v.strip()]
        return cast(value)

    def bool(self, key: str, default: bool | None = None) -> bool:
        """Get a boolean secret."""
        return self(key, default=default, cast=bool)

    def int(self, key: str, default: int | None = None) -> int:
        """Get an integer secret."""
        return self(key, default=default, cast=int)

    def float(self, key: str, default: float | None = None) -> float:
        """Get a float secret."""
        return self(key, default=default, cast=float)

    def list(self, key: str, default: list | None = None) -> list:
        """Get a comma-separated list secret."""
        return self(key, default=default or [], cast=list)


# Singleton instance
secrets = SecretLoader()
