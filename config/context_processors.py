import os
import time
from functools import lru_cache

from django.conf import settings

from config.settings import default_static_asset_version


@lru_cache(maxsize=8)
def _static_asset_version_for_bucket(bucket: int) -> str:
    return default_static_asset_version()


def _current_static_asset_version() -> str:
    configured_version = os.getenv("STATIC_ASSET_VERSION", "").strip()
    if configured_version:
        return getattr(settings, "STATIC_ASSET_VERSION", configured_version)
    return _static_asset_version_for_bucket(int(time.time() // 2))


def asset_version(request):
    return {
        "static_asset_version": _current_static_asset_version(),
    }
