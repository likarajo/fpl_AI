"""Shared CLI helpers for language selection."""

from __future__ import annotations

import argparse
from typing import Optional, Sequence, Tuple

from .locale import SUPPORTED_LANGUAGES, init_language
from .translate import t


def add_language_argument(parser: argparse.ArgumentParser) -> None:
    """Attach a ``--lang`` / ``--language`` option to ``parser``."""
    parser.add_argument(
        '--lang',
        '--language',
        dest='lang',
        default=None,
        metavar='CODE',
        help=t('cli.lang_help'),
    )


def parse_lang_from_argv(argv: Optional[Sequence[str]] = None) -> Tuple[Optional[str], list]:
    """Extract ``--lang`` from argv without requiring a full ArgumentParser.

    Returns ``(lang_or_None, remaining_argv)``. Unknown locales are accepted here;
    ``init_language`` / ``resolve_language`` apply the English fallback.
    """
    parser = argparse.ArgumentParser(add_help=False)
    add_language_argument(parser)
    args, remaining = parser.parse_known_args(argv)
    return args.lang, remaining


def bootstrap_language(argv: Optional[Sequence[str]] = None) -> Tuple[str, list]:
    """Parse language from argv/env/locale and return ``(code, remaining_argv)``."""
    lang, remaining = parse_lang_from_argv(argv)
    code = init_language(lang)
    return code, remaining
