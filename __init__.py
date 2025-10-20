"""
Japanese Flashcard Analyzer - Anki Add-on
Analyzes Japanese flashcards with powerful language transform features
"""

from aqt import mw, gui_hooks
from aqt.utils import showInfo, showText
from html import escape
from anki.cards import Card
from anki.notes import Note

from .language_transforms_yomitan import JapaneseTransformer
from .configuration import config


class JapaneseAnalyzer:
    """Main class for the Japanese Analyzer add-on"""

    def __init__(self):
        self.transformer = JapaneseTransformer()
        self.setup_hooks()

    def setup_hooks(self):
        """Setup Anki hooks"""
        if config.get("show_browser_context_menu", True):
            # Add context menu to card browser
            gui_hooks.browser_will_show_context_menu.append(
                self.on_browser_context_menu
            )

        if config.get("show_reviewer_context_menu", True):
            # Add context menu to reviewer
            gui_hooks.reviewer_will_show_context_menu.append(
                self.on_reviewer_context_menu
            )

    def on_browser_context_menu(self, browser, menu):
        """Add menu item to browser context menu"""
        selected_cards = browser.selectedCards()
        if not selected_cards:
            return

        action = menu.addAction("Analyze Japanese Cards")
        action.triggered.connect(
            lambda: self.analyze_selected_cards(browser, selected_cards)
        )

    def on_reviewer_context_menu(self, reviewer, menu):
        """Add menu item to reviewer context menu"""
        if not reviewer.card:
            return

        action = menu.addAction("Analyze Current Card")
        action.triggered.connect(lambda: self.analyze_current_card(reviewer.card))

    def analyze_selected_cards(self, browser, card_ids):
        """Analyze selected cards in browser"""
        results = []
        found_japanese_text = False
        max_results = config.get("max_results_display", 20)

        for card_id in card_ids[:max_results]:
            try:
                card = mw.col.get_card(card_id)
                note = card.note()

                # Extract Japanese text from note fields
                japanese_fields = self.extract_japanese_fields(note)
                if japanese_fields:
                    found_japanese_text = True

                for field_name, field_data in japanese_fields.items():
                    text = field_data["text"]
                    expression = field_data.get("expression")
                    sentence_plain = field_data.get("sentence", text)
                    expression_normalized = expression.strip() if expression else None
                    extracted_normalized = text.strip()
                    if (
                        expression_normalized
                        and extracted_normalized == expression_normalized
                    ):
                        continue
                    analysis = self.transformer.analyze_term(
                        text, expression=expression
                    )
                    if analysis["transformations"]:
                        results.append(
                            {
                                "card_id": card_id,
                                "field": field_name,
                                "text": text,
                                "sentence": sentence_plain,
                                "expression": expression,
                                "analysis": analysis,
                            }
                        )
            except Exception as e:
                continue

        # Show results
        self.show_analysis_results(results, found_japanese_text, context="Browser")

    def analyze_current_card(self, card: Card):
        """Analyze current card in reviewer"""
        try:
            note = card.note()
            japanese_fields = self.extract_japanese_fields(note)
            found_japanese_text = bool(japanese_fields)

            results = []
            for field_name, field_data in japanese_fields.items():
                text = field_data["text"]
                expression = field_data.get("expression")
                sentence_plain = field_data.get("sentence", text)
                expression_normalized = expression.strip() if expression else None
                extracted_normalized = text.strip()
                if (
                    expression_normalized
                    and extracted_normalized == expression_normalized
                ):
                    continue
                analysis = self.transformer.analyze_term(text, expression=expression)
                results.append(
                    {
                        "card_id": card.id,
                        "field": field_name,
                        "text": text,
                        "sentence": sentence_plain,
                        "expression": expression,
                        "analysis": analysis,
                    }
                )

            self.show_analysis_results(results, found_japanese_text, context="Reviewer")
        except Exception as e:
            showInfo(f"Error analyzing card: {str(e)}")

    def extract_japanese_fields(self, note: Note) -> dict:
        """Extract fields containing Japanese text from a note"""
        japanese_fields = {}
        min_length = config.get("min_text_length", 1)

        # Get Expression field for prioritization
        expression_field = None
        expression_field_name = config.get("expression_field", "").strip()
        if expression_field_name and expression_field_name in note.keys():
            expression_field = note[expression_field_name].strip()

        target_fields = self.get_configured_target_fields()

        for field_name in target_fields:
            if field_name not in note.keys():
                continue

            text = note[field_name]
            sentence_plain = self.strip_html(text)
            extract_tags = config.get("extract_tags", ["b"]) or []
            if isinstance(extract_tags, str):
                extract_tags = [extract_tags]
            extracted_texts = self.extract_tagged_text(text, extract_tags)

            if extracted_texts:
                candidate_entries = extracted_texts
            else:
                candidate_entries = [(None, sentence_plain)]

            for tag_used, candidate in candidate_entries:
                cleaned_text = candidate.strip()
                if (
                    self.contains_japanese(cleaned_text)
                    and len(cleaned_text) >= min_length
                ):
                    field_label = field_name
                    if tag_used:
                        field_label = f"{field_name} (<{tag_used}>)"
                    japanese_fields[field_label] = {
                        "text": cleaned_text,
                        "expression": expression_field,
                        "sentence": sentence_plain,
                    }
                    break  # Only take the first suitable text

            if japanese_fields:
                break  # stop after first field with Japanese text
        return japanese_fields

    def extract_tagged_text(self, html_text: str, tags: list) -> list:
        """Extract text from the first available HTML tag in the provided list."""
        if not tags:
            return []

        import re

        results = []
        for tag in tags:
            pattern = rf"<{tag}(?![A-Za-z0-9])[^>]*>(.*?)</{tag}>"
            matches = re.findall(pattern, html_text, re.DOTALL | re.IGNORECASE)

            for match in matches:
                cleaned = re.sub(r"<[^>]+>", "", match)
                cleaned = re.sub(r"&[a-zA-Z]+;", "", cleaned)
                cleaned = cleaned.strip()
                if cleaned:
                    results.append((tag, cleaned))

            if results:
                break  # Stop at first tag type that yields content

        return results

    def contains_japanese(self, text: str) -> bool:
        """Check if text contains Japanese characters"""
        for char in text:
            code = ord(char)
            # Hiragana, Katakana, and Kanji ranges
            if (
                0x3040 <= code <= 0x309F  # Hiragana
                or 0x30A0 <= code <= 0x30FF  # Katakana
                or 0x4E00 <= code <= 0x9FFF
            ):  # Kanji
                return True
        return False

    def strip_html(self, text: str) -> str:
        """Strip HTML tags from text"""
        import re

        # Remove HTML tags
        text = re.sub(r"<[^>]+>", "", text)
        # Remove HTML entities
        text = re.sub(r"&[a-zA-Z]+;", "", text)
        return text

    def get_configured_target_fields(self) -> list:
        """Return normalized list of configured fields to analyze."""
        target_field_config = config.get("target_field", "Sentence")
        if isinstance(target_field_config, (list, tuple)):
            return [
                str(name).strip()
                for name in target_field_config
                if str(name).strip()
            ]

        target_name = str(target_field_config).strip()
        return [target_name] if target_name else []

    def show_analysis_results(self, results, found_text, context="Browser"):
        """Show analysis results for multiple cards"""
        scope = "selected cards" if context != "Reviewer" else "current card"
        if not results:
            target_fields = ", ".join(self.get_configured_target_fields()) or "configured fields"
            if found_text:
                showInfo(f"No transformations found in {scope} for {target_fields}.")
            else:
                showInfo(f"No Japanese text found in {scope} for {target_fields}.")
            return

        max_transforms = config.get("max_transforms_per_result", 5)
        show_conditions = config.get("show_conditions", True)

        output = []
        for result in results:
            output.append(f"Card ID: {result['card_id']}")
            field_line = f"Field: {result['field']}"
            expression_value = result.get("expression")
            if expression_value:
                field_line += f" (Expression: {expression_value})"
            output.append(field_line)
            sentence_text = result.get("sentence", result["text"])
            output.append(f"Sentence:\n{sentence_text}")
            output.append(f"Extracted Term:\n{result['text']}")
            output.append(
                f"Base forms: {', '.join(result['analysis']['base_forms'][:5])}"
            )

            transformations = result["analysis"]["transformations"]
            if transformations:
                output.append("Transformations:")
                for trans in transformations[:max_transforms]:
                    transforms_chain = " → ".join(trans["transforms"])
                    transform_line = f"  → {trans['base_form']} ({transforms_chain})"
                    if show_conditions and trans["conditions"]:
                        transform_line += f" [{', '.join(trans['conditions'])}]"
                    output.append(transform_line)
                    original_segment = trans.get("original_segment")
                    if original_segment and original_segment != trans["base_form"]:
                        output.append(f"     Original segment: {original_segment}")
                    for detail in trans.get("transform_details", []) or []:
                        description = (detail.get("description") or "").strip()
                        if not description:
                            continue
                        name = detail.get("name") or detail.get("id")
                        desc_lines = [
                            line.strip()
                            for line in description.splitlines()
                            if line.strip()
                        ]
                        if not desc_lines:
                            continue
                        output.append(f"     {name}:")
                        for desc_line in desc_lines:
                            output.append(f"       {desc_line}")
            output.append("")

        if len(results) > config.get("max_results_display", 20):
            output.append(
                f"... and {len(results) - config.get('max_results_display', 20)} more results"
            )

        showInfo(
            "\n".join(output),
            title="Japanese Analysis (Reviewer)"
            if context == "Reviewer"
            else "Japanese Analysis (Browser)",
        )


# Initialize the add-on
analyzer = JapaneseAnalyzer()
