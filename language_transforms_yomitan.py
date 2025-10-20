"""
Japanese Language Transforms Module
Strictly following Yomitan's original algorithm implementation
"""

import json
from pathlib import Path
import re
import unicodedata
from typing import Callable, Dict, List, NamedTuple, Optional
from dataclasses import dataclass


class TraceFrame(NamedTuple):
    """Represents a single frame in the transformation trace"""

    transform: str
    rule_index: int
    text: str


@dataclass
class TransformedText:
    """Represents a transformed text result (matches Yomitan's TransformedText)"""

    text: str
    conditions: int  # Bit flags for conditions
    trace: List[TraceFrame]


@dataclass
class Rule:
    """Represents a transformation rule (matches Yomitan's Rule)"""

    type: str
    is_inflected: re.Pattern
    deinflect: Callable[[str], str]
    conditions_in: int
    conditions_out: int


@dataclass
class Transform:
    """Represents a language transformation (matches Yomitan's Transform)"""

    id: str
    name: str
    description: str
    rules: List[Rule]
    heuristic: re.Pattern


DATA_PATH = (
    Path(__file__).resolve().parent / "docs" / "reference" / "japanese-transforms.json"
)
try:
    with DATA_PATH.open(encoding="utf-8") as file:
        JAPANESE_TRANSFORMS_SPEC = json.load(file)
except FileNotFoundError as exc:
    raise RuntimeError(
        "Missing reference data: expected docs/reference/japanese-transforms.json"
    ) from exc


class JapaneseTransformer:
    """Main class for Japanese language transformations - strictly following Yomitan's algorithm"""

    def __init__(self):
        self._next_flag_index = 0
        self._transforms: List[Transform] = []
        self._condition_type_to_condition_flags_map: Dict[str, int] = {}
        self._part_of_speech_to_condition_flags_map: Dict[str, int] = {}
        self._transform_metadata: Dict[str, Dict[str, str]] = {}

        # Initialize conditions and transforms
        self._initialize_conditions()
        self._initialize_transforms()

    def _initialize_conditions(self):
        """Initialize condition flags using the reference specification."""
        condition_entries = [
            (cond["id"], cond) for cond in JAPANESE_TRANSFORMS_SPEC["conditions"]
        ]
        condition_flags_map, next_flag_index = self._get_condition_flags_map(
            condition_entries,
            self._next_flag_index,
        )
        self._next_flag_index = next_flag_index

        for condition_type, condition_data in condition_entries:
            flags = condition_flags_map.get(condition_type)
            if flags is None:
                continue
            self._condition_type_to_condition_flags_map[condition_type] = flags
            if condition_data.get("isDictionaryForm"):
                self._part_of_speech_to_condition_flags_map[condition_type] = flags

    def _get_condition_flags_map(self, conditions, next_flag_index):
        """Convert conditions to bit flags (matches Yomitan's _getConditionFlagsMap)"""
        condition_flags_map = {}
        targets = conditions

        while targets:
            next_targets = []
            for target in targets:
                condition_type, condition = target
                sub_conditions = condition.get("subConditions") or None

                if sub_conditions is None:
                    if next_flag_index >= 32:
                        raise ValueError("Maximum number of conditions was exceeded")
                    flags = 1 << next_flag_index
                    next_flag_index += 1
                else:
                    multi_flags = self._get_condition_flags_strict(
                        condition_flags_map, sub_conditions
                    )
                    if multi_flags is None:
                        next_targets.append(target)
                        continue
                    else:
                        flags = multi_flags

                condition_flags_map[condition_type] = flags

            if len(next_targets) == len(targets):
                raise ValueError("Maximum number of conditions was exceeded")
            targets = next_targets

        return condition_flags_map, next_flag_index

    def _get_condition_flags_strict(self, condition_flags_map, condition_types):
        """Get condition flags for given types (matches Yomitan's _getConditionFlagsStrict)"""
        flags = 0
        for condition_type in condition_types:
            flags2 = condition_flags_map.get(condition_type)
            if flags2 is None:
                return None
            flags |= flags2
        return flags

    def _get_condition_flags(self, condition_flags_map, condition_types):
        """Get condition flags for given types (matches Yomitan's _getConditionFlags)"""
        flags = 0
        for condition_type in condition_types:
            flags2 = condition_flags_map.get(condition_type, 0)
            flags |= flags2
        return flags

    @staticmethod
    def conditions_match(current_conditions, next_conditions):
        """Check if conditions match (matches Yomitan's conditionsMatch)"""
        return current_conditions == 0 or (current_conditions & next_conditions) != 0

    @staticmethod
    def create_transformed_text(text, conditions, trace):
        """Create a TransformedText object (matches Yomitan's createTransformedText)"""
        return TransformedText(text, conditions, trace)

    def _extend_trace(self, trace, new_frame):
        """Extend trace with new frame (matches Yomitan's _extendTrace)"""
        new_trace = [new_frame]
        for frame in trace:
            new_trace.append(frame)
        return new_trace

    def transform(self, source_text):
        """Main transformation method (matches Yomitan's transform method exactly)"""
        results = [self.create_transformed_text(source_text, 0, [])]

        # Use index-based loop that dynamically checks length (mimics JavaScript's for loop)
        i = 0
        while i < len(results):
            transformed_text = results[i]
            text = transformed_text.text
            conditions = transformed_text.conditions
            trace = transformed_text.trace

            for transform in self._transforms:
                # Heuristic pre-filtering
                if not transform.heuristic.search(text):
                    continue

                transform_id = transform.id
                rules = transform.rules

                for j, rule in enumerate(rules):
                    # Condition matching
                    if not self.conditions_match(conditions, rule.conditions_in):
                        continue

                    # Pattern matching
                    if not rule.is_inflected.search(text):
                        continue

                    # Cycle detection
                    is_cycle = any(
                        frame.transform == transform_id
                        and frame.rule_index == j
                        and frame.text == text  # 检查当前文本，不是变换后的文本
                        for frame in trace
                    )

                    if is_cycle:
                        continue

                    # Apply transformation
                    deinflected_text = rule.deinflect(text)
                    new_trace = self._extend_trace(
                        trace, TraceFrame(transform_id, j, text)
                    )

                    results.append(
                        self.create_transformed_text(
                            deinflected_text, rule.conditions_out, new_trace
                        )
                    )

            i += 1

        return results

    def _initialize_transforms(self):
        """Initialize transformation rules based on the reference data."""
        self._transform_metadata.clear()
        for transform_spec in JAPANESE_TRANSFORMS_SPEC["transforms"]:
            rules: List[Rule] = []
            for rule_spec in transform_spec["rules"]:
                rule_type = rule_spec.get("type")
                if rule_type != "suffix":
                    raise ValueError(f"Unsupported rule type: {rule_type}")
                rules.append(
                    self._create_suffix_rule(
                        rule_spec["inflected"],
                        rule_spec["deinflected"],
                        rule_spec.get("conditionsIn") or [],
                        rule_spec.get("conditionsOut") or [],
                    )
                )
            heuristic = self._build_heuristic(rules)
            transform_id = transform_spec["id"]
            transform_name = transform_spec.get("name", transform_id)
            transform_description = transform_spec.get("description", "")
            self._transforms.append(
                Transform(
                    id=transform_id,
                    name=transform_name,
                    description=transform_description,
                    rules=rules,
                    heuristic=heuristic,
                )
            )
            self._transform_metadata[transform_id] = {
                "id": transform_id,
                "name": transform_name,
                "description": transform_description,
            }

    def _build_heuristic(self, rules: List[Rule]) -> re.Pattern:
        """Constructs pattern pre-filters identical to Yomitan's implementation."""
        if not rules:
            return re.compile("(?!)")
        pattern = "|".join(rule.is_inflected.pattern for rule in rules)
        return re.compile(pattern)

    def _create_suffix_rule(
        self, inflected_suffix, deinflected_suffix, conditions_in, conditions_out
    ):
        """Helper method to create suffix rules"""
        conditions_in = conditions_in or []
        conditions_out = conditions_out or []
        suffix_regex = re.compile(inflected_suffix + "$")
        conditions_in_flags = self._get_condition_flags(
            self._condition_type_to_condition_flags_map, conditions_in
        )
        conditions_out_flags = self._get_condition_flags(
            self._condition_type_to_condition_flags_map, conditions_out
        )

        def deinflect_func(text: str) -> str:
            if inflected_suffix:
                base = text[: -len(inflected_suffix)]
            else:
                base = text
            return base + deinflected_suffix

        return Rule(
            type="suffix",
            is_inflected=suffix_regex,
            deinflect=deinflect_func,
            conditions_in=conditions_in_flags,
            conditions_out=conditions_out_flags,
        )

    @staticmethod
    def _normalize_japanese(text: Optional[str]) -> str:
        """Normalize Japanese text for comparison (convert katakana to hiragana, NFKC normalization)."""
        if not text:
            return ""
        normalized = unicodedata.normalize("NFKC", text)
        chars = []
        for char in normalized:
            code = ord(char)
            if 0x30A1 <= code <= 0x30FA:
                chars.append(chr(code - 0x60))  # Katakana to Hiragana
            elif code == 0x30FD:  # Katakana iteration mark → hiragana iteration mark
                chars.append(chr(0x309D))
            elif code == 0x30FE:  # voiced iteration mark
                chars.append(chr(0x309E))
            else:
                chars.append(char)
        return "".join(chars)

    def analyze_term(self, term: str, expression: str = None) -> Dict:
        """
        Analyze a Japanese term and return detailed transformation information
        """
        results = self.transform(term)

        analysis = {"original": term, "base_forms": [], "transformations": []}

        # Collect all transformations and deduplicate
        transformations = []
        seen_transforms = set()  # Track (base_form, transform_chain) pairs

        for result in results:
            if result.trace:  # Only include results with transformations
                # Check if this result ends in a dictionary form
                is_dictionary_form = any(
                    self._part_of_speech_to_condition_flags_map.get(cond_type, 0)
                    & result.conditions
                    for cond_type in ["v1", "v5", "vk", "vs", "vz", "adj-i"]
                )

                # Create transform chain from trace
                transform_chain = [frame.transform for frame in result.trace]

                # Create a unique key for deduplication
                transform_key = (result.text, tuple(transform_chain))

                # Only add if we haven't seen this exact transformation before
                if transform_key not in seen_transforms:
                    seen_transforms.add(transform_key)

                    base_form_text = result.text
                    if expression:
                        normalized_base = self._normalize_japanese(base_form_text)
                        normalized_expression = self._normalize_japanese(expression)
                        if (
                            normalized_expression
                            and normalized_expression in normalized_base
                        ):
                            base_form_text = expression

                    transform_info = {
                        "base_form": base_form_text,
                        "transforms": transform_chain,
                        "conditions": self._get_condition_types_from_flags(
                            result.conditions
                        ),
                        "is_dictionary_form": is_dictionary_form,
                        "transform_details": [
                            {
                                "id": transform_id,
                                "name": self._transform_metadata.get(
                                    transform_id, {}
                                ).get("name", transform_id),
                                "description": self._transform_metadata.get(
                                    transform_id, {}
                                ).get("description", ""),
                            }
                            for transform_id in transform_chain
                        ],
                        "expression": expression,
                    }
                    transformations.append(transform_info)

        # Sort by:
        # 1. Match with expression field (if provided) - HIGHEST PRIORITY
        # 2. Dictionary form first (True > False)
        # 3. Prefer explicit dictionary form conditions (v1d, v5d) over general (v1, v5)
        # 4. Then by FEWER transforms (shorter path is better)
        def get_sort_key(x):
            matches_expression = expression and x["base_form"] == expression
            is_dict = x["is_dictionary_form"]
            has_dict_condition = any(
                c in ["v1d", "v5d", "v1", "v5", "vk", "vs", "vz", "adj-i"]
                for c in x["conditions"]
            )
            has_explicit_dict = any(c in ["v1d", "v5d"] for c in x["conditions"])
            path_length = len(x["transforms"])
            return (
                matches_expression,
                is_dict,
                has_dict_condition,
                has_explicit_dict,
                -path_length,
            )

        transformations.sort(key=get_sort_key, reverse=True)

        # Limit to shortest path per base form (like Yomitan)
        final_transformations = []
        seen_base_forms = set()

        for trans in transformations:
            base_form = trans["base_form"]
            if base_form not in seen_base_forms:
                seen_base_forms.add(base_form)
                final_transformations.append(trans)
                # Limit to reasonable number of results
                if len(final_transformations) >= 10:
                    break

        if expression:
            expression_matches = [
                t for t in final_transformations if t["base_form"] == expression
            ]
            if expression_matches:
                analysis["transformations"] = expression_matches
            else:
                analysis["transformations"] = final_transformations
        else:
            analysis["transformations"] = final_transformations

        # Extract base forms preferring expression match (if provided)
        base_forms: List[str] = []
        if expression:
            for trans in final_transformations:
                if trans["base_form"] == expression:
                    base_forms.append(expression)
                    break
        if not base_forms:
            seen = set()
            for trans in final_transformations:
                base_form = trans["base_form"]
                if base_form not in seen:
                    seen.add(base_form)
                    base_forms.append(base_form)
        if not base_forms:
            base_forms = [term]
        analysis["base_forms"] = base_forms

        return analysis

    def _get_condition_types_from_flags(self, flags: int) -> List[str]:
        """Convert condition flags back to condition type names"""
        condition_types = []
        for (
            condition_type,
            condition_flags,
        ) in self._condition_type_to_condition_flags_map.items():
            if flags & condition_flags:
                condition_types.append(condition_type)
        return condition_types
