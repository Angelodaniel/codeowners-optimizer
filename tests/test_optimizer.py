#!/usr/bin/env python3
"""
Tests for CODEOWNERS Optimizer
"""

import unittest
from codeowners_optimizer import CodeOwnersOptimizer


class TestCodeOwnersOptimizer(unittest.TestCase):
    """Test cases for CODEOWNERS Optimizer."""

    def setUp(self):
        """Set up test fixtures."""
        self.optimizer = CodeOwnersOptimizer()

    def test_parse_simple_rule(self):
        """Test parsing a simple CODEOWNERS rule."""
        content = "*.py @python-team"
        rules = self.optimizer.parse_codeowners_file(content)
        
        self.assertEqual(len(rules), 1)
        rule = rules[0]
        self.assertEqual(rule.pattern, "*.py")
        self.assertEqual(rule.owners, ["@python-team"])
        self.assertFalse(rule.is_negated)
        self.assertFalse(rule.is_comment)

    def test_parse_comment(self):
        """Test parsing comments."""
        content = "# This is a comment\n*.py @python-team"
        rules = self.optimizer.parse_codeowners_file(content)
        
        self.assertEqual(len(rules), 2)
        self.assertTrue(rules[0].is_comment)
        self.assertFalse(rules[1].is_comment)

    def test_parse_negated_rule(self):
        """Test parsing negated rules."""
        content = "!*.log @devops-team"
        rules = self.optimizer.parse_codeowners_file(content)
        
        self.assertEqual(len(rules), 1)
        rule = rules[0]
        self.assertEqual(rule.pattern, "*.log")
        self.assertTrue(rule.is_negated)

    def test_specificity_calculation(self):
        """Test specificity score calculation."""
        # Test exact file (highest specificity)
        score1 = self.optimizer._calculate_specificity("Button.tsx")
        self.assertGreater(score1, 1000)
        
        # Test wildcard pattern (lower specificity)
        score2 = self.optimizer._calculate_specificity("*.tsx")
        self.assertLess(score2, score1)
        
        # Test catch-all (lowest specificity)
        score3 = self.optimizer._calculate_specificity("*")
        self.assertLess(score3, score2)

    def test_rule_ordering(self):
        """Test that rules are ordered correctly."""
        content = """src/components/Button.tsx @ui-team
src/components/ @frontend-team
src/ @full-stack-team
* @general-team"""
        
        rules = self.optimizer.parse_codeowners_file(content)
        optimized = self.optimizer.optimize_rules(rules)
        
        # Get actual rules (not comments)
        actual_rules = [r for r in optimized if not r.is_comment and not r.is_empty]
        
        # Should be ordered from least specific to most specific
        patterns = [r.pattern for r in actual_rules]
        expected_order = ["*", "src/", "src/components/", "src/components/Button.tsx"]
        self.assertEqual(patterns, expected_order)

    def test_validation(self):
        """Test rule validation."""
        # Test valid rules
        content = "*.py @python-team\nsrc/ @backend-team"
        rules = self.optimizer.parse_codeowners_file(content)
        issues = self.optimizer.validate_rules(rules)
        self.assertEqual(len(issues), 0)
        
        # Test invalid pattern
        content = "*.py @python-team\nsrc/ @backend-team\ninvalid pattern with spaces @team"
        rules = self.optimizer.parse_codeowners_file(content)
        issues = self.optimizer.validate_rules(rules)
        self.assertGreater(len(issues), 0)

    def test_preserve_comments(self):
        """Test that comments are preserved."""
        content = """# Header comment
*.py @python-team
# Middle comment
src/ @backend-team
# Footer comment"""
        
        rules = self.optimizer.parse_codeowners_file(content)
        optimized = self.optimizer.optimize_rules(rules)
        output = self.optimizer.generate_output(optimized)
        
        self.assertIn("# Header comment", output)
        self.assertIn("# Middle comment", output)
        self.assertIn("# Footer comment", output)

    def test_empty_file(self):
        """Test handling of empty file."""
        content = ""
        rules = self.optimizer.parse_codeowners_file(content)
        optimized = self.optimizer.optimize_rules(rules)
        self.assertEqual(len(optimized), 0)

    def test_whitespace_only_lines(self):
        """Test handling of whitespace-only lines."""
        content = "   \n*.py @python-team\n  \n"
        rules = self.optimizer.parse_codeowners_file(content)
        optimized = self.optimizer.optimize_rules(rules)
        
        # Should preserve whitespace lines
        whitespace_rules = [r for r in optimized if r.is_empty]
        self.assertGreater(len(whitespace_rules), 0)


if __name__ == "__main__":
    unittest.main()
