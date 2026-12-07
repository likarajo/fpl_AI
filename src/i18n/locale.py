"""Language resolution: CLI/--lang, FPL_LANG, system locale, English fallback."""

from __future__ import annotations

import locale
import os
from typing import Optional

# Languages shipped with starter catalogs.
SUPPORTED_LANGUAGES = ('en', 'es', 'fr', 'pt')

_DEFAULT = 'en'
_current_language = _DEFAULT


def _normalize(code: Optional[str]) -> Optional[str]:
    """Normalize a locale/language tag to a two-letter language code."""
    if not code:
        return None
    code = code.strip().replace('_', '-')
    if not code or code.upper() in ('C', 'POSIX'):
        return None
    # e.g. en-US, fr_FR.UTF-8, es
    primary = code.split('-')[0].split('.')[0].lower()
    if len(primary) == 2 and primary.isalpha():
        return primary
    return None


def _from_environment() -> Optional[str]:
    """Read FPL_LANG, then common locale env vars."""
    for key in ('FPL_LANG', 'LC_ALL', 'LC_MESSAGES', 'LANG'):
        value = os.environ.get(key)
        normalized = _normalize(value)
        if normalized:
            return normalized
    return None


def _from_system_locale() -> Optional[str]:
    """Best-effort system locale detection."""
    try:
        language_code, _ = locale.getlocale()
    except (ValueError, TypeError):
        language_code = None
    normalized = _normalize(language_code)
    if normalized:
        return normalized
    # Older Python still exposes getdefaultlocale; ignore if missing/deprecated path fails.
    get_default = getattr(locale, 'getdefaultlocale', None)
    if get_default is None:
        return None
    try:
        language_code, _ = get_default()
    except (ValueError, TypeError):
        return None
    return _normalize(language_code)


def resolve_language(explicit: Optional[str] = None) -> str:
    """Pick a language code with English fallback for unknown locales.

    Priority:
      1. Explicit value (e.g. --lang)
      2. FPL_LANG / locale environment variables
      3. System locale
      4. English
    """
    for candidate in (explicit, _from_environment(), _from_system_locale()):
        normalized = _normalize(candidate) if candidate is not None else None
        if not normalized:
            continue
        if normalized in SUPPORTED_LANGUAGES:
            return normalized
        # Unknown locale: do not crash; fall through to English.
        return _DEFAULT
    return _DEFAULT


def set_language(language: Optional[str] = None) -> str:
    """Set the active language and return the resolved code."""
    global _current_language
    _current_language = resolve_language(language)
    return _current_language


def get_language() -> str:
    """Return the currently active language code."""
    return _current_language


def init_language(explicit: Optional[str] = None) -> str:
    """Initialize language for a script entry point."""
    return set_language(explicit)
