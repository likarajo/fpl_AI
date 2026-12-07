# Translations

Local JSON message catalogs for fpl_AI. Strings are resolved in-process with an English fallback. Nothing is sent to third-party or online translation services.

## Languages

| Code | Language   | Status |
|------|------------|--------|
| `en` | English    | Source of truth |
| `es` | Spanish    | **Machine-drafted — needs native-speaker review** |
| `fr` | French     | **Machine-drafted — needs native-speaker review** |
| `pt` | Portuguese | **Machine-drafted — needs native-speaker review** |

Player names, team names, and FPL API field values stay in their original form and are not translated.

## How language is chosen

1. `--lang` / `--language` on supported entry points (`ai.py`, scrapers that accept the flag)
2. `FPL_LANG` environment variable
3. System locale (`LANG` / `LC_ALL` / `locale.getdefaultlocale()`)
4. English fallback (also used for unknown locales)

Examples:

```bash
cd src
python ai.py --lang es
FPL_LANG=fr python ai.py
```

## How to add a language

1. Copy `locales/en.json` to `locales/<code>.json` (ISO 639-1 two-letter code).
2. Translate every value. Keep `{placeholders}` unchanged. Do not translate player or club names that appear in messages.
3. Add `<code>` to `SUPPORTED_LANGUAGES` in `locale.py`.
4. Mark the new catalog as machine-drafted or human-reviewed in this README.
5. Run `python -m unittest discover -s tests -v` from the repo root (or `pytest` if you prefer) to confirm key parity and fallbacks.
