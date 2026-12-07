"""Load JSON message catalogs and look up translated strings."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

from .locale import SUPPORTED_LANGUAGES, get_language

_LOCALES_DIR = Path(__file__).resolve().parent / 'locales'
_FALLBACK = 'en'


@lru_cache(maxsize=None)
def _load_catalog(language: str) -> Dict[str, str]:
    path = _LOCALES_DIR / f'{language}.json'
    if not path.is_file():
        return {}
    with path.open(encoding='utf-8') as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f'Catalog {path} must be a JSON object of string keys')
    return {str(key): str(value) for key, value in data.items()}


def available_languages() -> Iterable[str]:
    """Languages that have a catalog file on disk."""
    found = []
    for language in SUPPORTED_LANGUAGES:
        if (_LOCALES_DIR / f'{language}.json').is_file():
            found.append(language)
    return found


def catalog_keys(language: str = _FALLBACK) -> Iterable[str]:
    """Return message keys for a language catalog."""
    return tuple(sorted(_load_catalog(language).keys()))


def t(key: str, **kwargs: Any) -> str:
    """Translate ``key`` using the active catalog, with English fallback.

    Missing keys fall back to English, then to the key itself.
    Optional ``format`` kwargs are applied with ``str.format``.
    """
    language = get_language()
    catalog = _load_catalog(language)
    text: Optional[str] = catalog.get(key)
    if text is None and language != _FALLBACK:
        text = _load_catalog(_FALLBACK).get(key)
    if text is None:
        text = key
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    return text


def clear_catalog_cache() -> None:
    """Clear loaded catalogs (useful in tests)."""
    _load_catalog.cache_clear()
