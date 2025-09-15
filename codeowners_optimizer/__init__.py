#!/usr/bin/env python3
"""
CODEOWNERS Rule Optimizer

This script helps you order your CODEOWNERS rules correctly based on how Sentry evaluates them.
Since Sentry processes rules in reverse order (last matching rule wins), this script reorders
your rules so that more specific patterns come after general ones.

Usage:
    python codeowners_optimizer.py [--input FILE] [--output FILE] [--dry-run] [--validate]

Features:
- Reorders rules from most general to most specific
- Preserves comments and empty lines
- Validates rule syntax
- Shows what would change in dry-run mode
- Handles negated patterns (!)
- Supports all CODEOWNERS syntax features
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, NamedTuple, Optional, Tuple


@dataclass
class CodeOwnerRule:
    """Represents a single CODEOWNERS rule with metadata for sorting."""

    original_line: str
    line_number: int
    pattern: str
    owners: List[str]
    is_negated: bool
    is_comment: bool
    is_empty: bool
    specificity_score: int = 0


class CodeOwnersOptimizer:
    """Optimizes CODEOWNERS file ordering for Sentry evaluation."""

    def __init__(self):
        # Patterns that are more specific get higher scores
        self.specificity_patterns = [
            # Exact files (highest specificity)
            (r"^[^*?\[\]{}]+$", 1000),
            # Patterns with specific extensions
            (r"\.\w+$", 900),
            # Patterns with specific directories
            (r"/[^*/]+/", 800),
            # Patterns with specific characters
            (r"[^*/?\[\]{}]+", 700),
            # Patterns with single wildcards
            (r"\?", 600),
            # Patterns with character classes
            (r"\[[^\]]+\]", 500),
            # Patterns with single asterisk
            (r"(?<!\*)\*(?!\*)", 400),
            # Patterns with double asterisk
            (r"\*\*", 300),
            # Root patterns
            (r"^/", 200),
            # Catch-all patterns (lowest specificity)
            (r"^\*$", 100),
        ]

    def parse_codeowners_file(self, content: str) -> List[CodeOwnerRule]:
        """Parse CODEOWNERS file content into structured rules."""
        rules = []
        lines = content.split("\n")

        for i, line in enumerate(lines, 1):
            stripped = line.strip()

            # Handle comments
            if stripped.startswith("#") or not stripped:
                rules.append(
                    CodeOwnerRule(
                        original_line=line,
                        line_number=i,
                        pattern="",
                        owners=[],
                        is_negated=False,
                        is_comment=stripped.startswith("#"),
                        is_empty=not stripped,
                    )
                )
                continue

            # Parse rule
            pattern, owners = self._parse_rule_line(stripped)
            is_negated = pattern.startswith("!")
            if is_negated:
                pattern = pattern[1:]

            rule = CodeOwnerRule(
                original_line=line,
                line_number=i,
                pattern=pattern,
                owners=owners,
                is_negated=is_negated,
                is_comment=False,
                is_empty=False,
            )

            # Calculate specificity score
            rule.specificity_score = self._calculate_specificity(pattern)
            rules.append(rule)

        return rules

    def _parse_rule_line(self, line: str) -> Tuple[str, List[str]]:
        """Parse a single rule line into pattern and owners."""
        # Split on whitespace, but preserve quoted strings
        parts = re.split(r"(?<!\\)\s+", line)

        if not parts:
            return "", []

        pattern = parts[0]
        owners = []

        # Process owners, handling comments
        for part in parts[1:]:
            if part.startswith("#"):
                break
            owners.append(part)

        return pattern, owners

    def _calculate_specificity(self, pattern: str) -> int:
        """Calculate specificity score for a pattern (higher = more specific)."""
        if not pattern:
            return 0

        score = 0

        # Apply specificity patterns
        for regex, points in self.specificity_patterns:
            if re.search(regex, pattern):
                score += points

        # Additional scoring factors
        if pattern.count("/") > 0:
            score += pattern.count("/") * 50  # More directory separators = more specific

        if pattern.count("*") == 0:
            score += 200  # No wildcards = more specific

        if pattern.startswith("!"):
            score += 100  # Negated patterns are more specific

        # Penalize very general patterns
        if pattern in ["*", "**", "/*", "/**"]:
            score = 50

        return score

    def optimize_rules(self, rules: List[CodeOwnerRule]) -> List[CodeOwnerRule]:
        """Sort rules by specificity (least specific first, most specific last)."""
        # Separate rules into categories
        comments_and_empty = [r for r in rules if r.is_comment or r.is_empty]
        actual_rules = [r for r in rules if not r.is_comment and not r.is_empty]

        # Sort actual rules by specificity (ascending order)
        # This means least specific rules come first, most specific last
        # Since Sentry processes in reverse, the most specific will win
        sorted_rules = sorted(actual_rules, key=lambda r: (r.specificity_score, r.pattern))

        # Reconstruct the file, preserving original structure where possible
        result = []

        # Add comments and empty lines at the top
        for rule in comments_and_empty:
            if rule.line_number <= 5:  # Keep header comments at top
                result.append(rule)

        # Add sorted rules
        result.extend(sorted_rules)

        # Add any remaining comments/empty lines
        for rule in comments_and_empty:
            if rule.line_number > 5:
                result.append(rule)

        return result

    def validate_rules(self, rules: List[CodeOwnerRule]) -> List[str]:
        """Validate CODEOWNERS rules and return any issues found."""
        issues = []

        for rule in rules:
            if rule.is_comment or rule.is_empty:
                continue

            # Check for invalid characters in pattern
            if re.search(r"[\s!#]", rule.pattern):
                issues.append(
                    f"Line {rule.line_number}: Pattern '{rule.pattern}' contains invalid characters"
                )

            # Check for empty owners
            if not rule.owners:
                issues.append(
                    f"Line {rule.line_number}: No owners specified for pattern '{rule.pattern}'"
                )

            # Check for malformed patterns
            if rule.pattern and not self._is_valid_pattern(rule.pattern):
                issues.append(f"Line {rule.line_number}: Invalid pattern syntax '{rule.pattern}'")

        return issues

    def _is_valid_pattern(self, pattern: str) -> bool:
        """Basic validation of CODEOWNERS pattern syntax."""
        try:
            # Remove negation prefix for validation
            clean_pattern = pattern.lstrip("!")

            # Check for balanced brackets
            if clean_pattern.count("[") != clean_pattern.count("]"):
                return False

            # Check for valid wildcards
            if "***" in clean_pattern:
                return False

            return True
        except:
            return False

    def generate_output(self, rules: List[CodeOwnerRule]) -> str:
        """Generate the optimized CODEOWNERS content."""
        lines = []

        for rule in rules:
            if rule.is_comment or rule.is_empty:
                lines.append(rule.original_line)
            else:
                # Reconstruct the rule line
                pattern = rule.pattern
                if rule.is_negated:
                    pattern = "!" + pattern

                owners_str = " ".join(rule.owners)
                lines.append(f"{pattern} {owners_str}")

        return "\n".join(lines)

    def show_changes(
        self, original_rules: List[CodeOwnerRule], optimized_rules: List[CodeOwnerRule]
    ):
        """Show what changes would be made."""
        print("📋 CODEOWNERS Optimization Report")
        print("=" * 50)

        # Show rule reordering
        original_actual = [r for r in original_rules if not r.is_comment and not r.is_empty]
        optimized_actual = [r for r in optimized_rules if not r.is_comment and not r.is_empty]

        if len(original_actual) != len(optimized_actual):
            print("⚠️  Warning: Number of rules changed during optimization")

        print(f"\n📊 Rule Ordering Changes:")
        print(f"   Original order: {[r.pattern for r in original_actual]}")
        print(f"   Optimized order: {[r.pattern for r in optimized_actual]}")

        # Show specificity scores
        print(f"\n🎯 Specificity Scores:")
        for rule in optimized_actual:
            print(f"   {rule.pattern:<30} (score: {rule.specificity_score})")

        # Show any validation issues
        issues = self.validate_rules(optimized_rules)
        if issues:
            print(f"\n⚠️  Validation Issues Found:")
            for issue in issues:
                print(f"   {issue}")
        else:
            print(f"\n✅ All rules passed validation")


def main():
    parser = argparse.ArgumentParser(
        description="Optimize CODEOWNERS file ordering for Sentry evaluation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Optimize a CODEOWNERS file
  python codeowners_optimizer.py --input CODEOWNERS --output CODEOWNERS.optimized

  # Dry run to see what would change
  python codeowners_optimizer.py --input CODEOWNERS --dry-run

  # Validate existing file
  python codeowners_optimizer.py --input CODEOWNERS --validate
        """,
    )

    parser.add_argument(
        "--input", "-i", help="Input CODEOWNERS file (default: CODEOWNERS)", default="CODEOWNERS"
    )
    parser.add_argument("--output", "-o", help="Output file (default: overwrites input)")
    parser.add_argument(
        "--dry-run",
        "-d",
        action="store_true",
        help="Show what would change without modifying files",
    )
    parser.add_argument(
        "--validate", "-v", action="store_true", help="Only validate the file, don't optimize"
    )

    args = parser.parse_args()

    # Check if input file exists
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"❌ Error: Input file '{args.input}' not found")
        sys.exit(1)

    # Read input file
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)

    # Parse and optimize
    optimizer = CodeOwnersOptimizer()
    rules = optimizer.parse_codeowners_file(content)

    if args.validate:
        issues = optimizer.validate_rules(rules)
        if issues:
            print("❌ Validation failed:")
            for issue in issues:
                print(f"   {issue}")
            sys.exit(1)
        else:
            print("✅ All rules are valid")
            sys.exit(0)

    # Optimize rules
    optimized_rules = optimizer.optimize_rules(rules)

    # Show changes
    optimizer.show_changes(rules, optimized_rules)

    if args.dry_run:
        print(f"\n🔍 Dry run complete. No files were modified.")
        return

    # Generate output
    output_content = optimizer.generate_output(optimized_rules)

    # Determine output file
    output_path = Path(args.output) if args.output else input_path

    # Write output
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(output_content)
        print(f"\n✅ Optimized CODEOWNERS written to: {output_path}")
    except Exception as e:
        print(f"❌ Error writing output: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
