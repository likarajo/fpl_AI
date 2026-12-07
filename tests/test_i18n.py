"""Tests for local JSON i18n catalogs and language resolution."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from i18n import (  # noqa: E402
    SUPPORTED_LANGUAGES,
    catalog_keys,
    get_language,
    resolve_language,
    set_language,
    t,
)
from i18n.translate import clear_catalog_cache  # noqa: E402


class CatalogParityTests(unittest.TestCase):
    def test_every_catalog_matches_english_keys(self):
        english_keys = set(catalog_keys('en'))
        self.assertTrue(english_keys, 'English catalog must not be empty')
        for language in SUPPORTED_LANGUAGES:
            with self.subTest(language=language):
                self.assertEqual(
                    set(catalog_keys(language)),
                    english_keys,
                    f'{language}.json keys must match en.json',
                )


class FallbackTests(unittest.TestCase):
    def setUp(self):
        clear_catalog_cache()
        self._previous = get_language()

    def tearDown(self):
        set_language(self._previous)
        clear_catalog_cache()

    def test_english_is_default(self):
        set_language('en')
        self.assertEqual(t('cli.email_sent'), 'Email sent.')

    def test_missing_key_falls_back_to_english_then_key(self):
        set_language('es')
        # Existing key differs from English.
        self.assertEqual(t('cli.email_sent'), 'Correo enviado.')
        # Unknown key returns the key itself after English miss.
        self.assertEqual(t('does.not.exist'), 'does.not.exist')

    def test_spanish_translation_used_when_selected(self):
        set_language('es')
        self.assertEqual(t('position.goalkeeper'), 'Portero')

    def test_format_placeholders(self):
        set_language('en')
        self.assertEqual(
            t('cli.evaluated_transfers', count=3),
            'Evaluated 3 transfers.',
        )


class LocaleResolutionTests(unittest.TestCase):
    def setUp(self):
        self._env = os.environ.copy()

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)
        set_language('en')

    def test_explicit_language_wins(self):
        os.environ['FPL_LANG'] = 'fr'
        self.assertEqual(resolve_language('es'), 'es')

    def test_fpl_lang_env_var(self):
        for key in ('LC_ALL', 'LC_MESSAGES', 'LANG'):
            os.environ.pop(key, None)
        os.environ['FPL_LANG'] = 'pt'
        with mock.patch('i18n.locale._from_system_locale', return_value=None):
            self.assertEqual(resolve_language(), 'pt')

    def test_unknown_locale_falls_back_to_english(self):
        self.assertEqual(resolve_language('zz'), 'en')
        self.assertEqual(resolve_language('de'), 'en')

    def test_unknown_locale_does_not_crash_on_translate(self):
        set_language('zz')
        self.assertEqual(get_language(), 'en')
        self.assertEqual(t('cli.email_sent'), 'Email sent.')

    def test_normalize_locale_tags(self):
        for key in ('LC_ALL', 'LC_MESSAGES', 'LANG', 'FPL_LANG'):
            os.environ.pop(key, None)
        os.environ['FPL_LANG'] = 'es_ES.UTF-8'
        with mock.patch('i18n.locale._from_system_locale', return_value=None):
            self.assertEqual(resolve_language(), 'es')


if __name__ == '__main__':
    unittest.main()
