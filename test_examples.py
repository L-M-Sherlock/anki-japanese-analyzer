#!/usr/bin/env python3
"""
Test examples for Japanese Flashcard Analyzer
Run this script to test the transformer without Anki
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from language_transforms_yomitan import JapaneseTransformer


def print_analysis(term, analysis):
    """Pretty print analysis results"""
    print("=" * 60)
    print(f"Original: {term}")
    print("=" * 60)
    print()

    print("Possible Base Forms:")
    print("-" * 60)
    for base_form in analysis["base_forms"][:10]:
        print(f"  • {base_form}")
    print()

    if analysis["transformations"]:
        print("Transformation Chains:")
        print("-" * 60)
        for i, trans in enumerate(analysis["transformations"][:10], 1):
            print(f"{i}. {trans['base_form']}")
            print(f"   Transforms: {' → '.join(trans['transforms'])}")
            if trans["conditions"]:
                print(f"   Conditions: {', '.join(trans['conditions'])}")
            print()
    else:
        print("No transformations found (might already be a base form)")
    print()


def main():
    """Run test examples"""
    transformer = JapaneseTransformer()

    # Test cases
    test_cases = [
        # Basic verb forms
        ("食べている", "eating (progressive)"),
        ("行きます", "go (polite)"),
        ("読んだ", "read (past)"),
        ("見ない", "not see"),
        # Ichidan verbs
        ("見られる", "can see / be seen"),
        ("食べた", "ate"),
        ("起きて", "wake up (te-form)"),
        # Godan verbs
        ("書いた", "wrote"),
        ("話します", "speak (polite)"),
        ("買わない", "not buy"),
        ("飲んで", "drink (te-form)"),
        # Irregular verbs
        ("している", "doing"),
        ("来ない", "not come"),
        ("できる", "can do"),
        # Adjectives
        ("大きくない", "not big"),
        ("美しかった", "was beautiful"),
        ("高くて", "expensive and..."),
        # Complex forms
        ("食べさせられた", "was made to eat"),
        ("行きたくない", "don't want to go"),
        ("読めなかった", "couldn't read"),
        ("食べていない", "not eating"),
        ("決まってる", "is decided (contraction)"),
        # Potential forms
        ("読める", "can read"),
        ("書ける", "can write"),
        ("話せる", "can speak"),
        # Causative forms
        ("食べさせる", "make eat"),
        ("行かせる", "make go"),
        # Volitional forms
        ("行こう", "let's go"),
        ("食べよう", "let's eat"),
        # Desire forms
        ("食べたい", "want to eat"),
        ("行きたい", "want to go"),
    ]

    print("Japanese Flashcard Analyzer - Test Examples")
    print("=" * 60)
    print()

    for term, description in test_cases:
        print(f"Testing: {term} ({description})")
        analysis = transformer.analyze_term(term)
        print_analysis(term, analysis)
        print()

    # Interactive mode
    print("=" * 60)
    print("Interactive Mode")
    print("=" * 60)
    print("Enter Japanese text to analyze (or 'quit' to exit):")
    print()

    while True:
        try:
            user_input = input("→ ").strip()
            if user_input.lower() in ["quit", "exit", "q"]:
                break
            if not user_input:
                continue

            analysis = transformer.analyze_term(user_input)
            print()
            print_analysis(user_input, analysis)

        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except EOFError:
            break


if __name__ == "__main__":
    main()
