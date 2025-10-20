# Japanese Flashcard Analyzer

Japanese Flashcard Analyzer is an Anki add-on that mirrors Yomitan's deinflection engine to analyze Japanese sentences on your flashcards. It extracts target text from your notes, runs configurable transformation chains, and surfaces dictionary forms and grammar hints that make review sessions faster.

## Features
- Yomitan-compatible verb and adjective deinflection with detailed trace output.
- Configurable HTML tag extraction so you can focus on bolded sentences, ruby text, or full fields.
- Context-menu actions in both the browser and reviewer for on-demand analysis.
- Optional prioritization using a dictionary-form expression field to reduce noise in the results.

## Installation
1. Clone or download this repository.
2. Build the packaged add-on:
   ```bash
   bash build_addon.sh
   ```
   The script creates `japanese-analyzer.ankiaddon`.
3. In Anki, open `Tools → Add-ons → Install from file…` and select the generated package.
4. Restart Anki to load the add-on.

## Configuration
- Edit the add-on's configuration inside Anki or adjust the defaults in `config.json`.
- `config.md` documents every option, including limits for transform depth, result counts, target fields, and tag extraction.
- Advanced users can inspect `configuration.py` for programmatic defaults and loading behavior.

## Development
- The main add-on entry point is `__init__.py`; language transforms live in `language_transforms_yomitan.py`, and reference data resides under `docs/reference/`.
- Run the test suite before packaging changes:
  ```bash
  pytest
  ```
- Use `build_addon.sh` to regenerate the distributable archive whenever you modify sources or documentation.

## License
This project is licensed under the GNU General Public License v3.0. See `LICENSE` for the full text.
