"""Lightweight in-app i18n for fpl_AI.

Uses local JSON message catalogs with English fallback.
No third-party or online translation services.
"""

from .locale import (
    SUPPORTED_LANGUAGES,
    get_language,
    init_language,
    resolve_language,
    set_language,
)
from .translate import available_languages, catalog_keys, t

__all__ = [
    'SUPPORTED_LANGUAGES',
    'available_languages',
    'catalog_keys',
    'get_language',
    'init_language',
    'resolve_language',
    'set_language',
    't',
]
