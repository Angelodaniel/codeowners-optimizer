# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-09-15

### Added
- Initial release of CODEOWNERS Optimizer
- Smart rule ordering based on Sentry evaluation logic
- Specificity scoring system for CODEOWNERS patterns
- Validation of CODEOWNERS syntax
- Dry-run mode to preview changes
- Support for all CODEOWNERS syntax features (negation, character classes, etc.)
- Comprehensive documentation and examples
- Command-line interface with multiple options

### Features
- Orders rules from most general to most specific
- Preserves comments and empty lines
- Handles negated patterns (`!`)
- Supports character classes (`[abc]`)
- Validates pattern syntax
- Shows detailed specificity scores
- Command-line interface with help

### Technical Details
- Pure Python implementation (no external dependencies)
- Compatible with Python 3.8+
- Follows Sentry's CODEOWNERS evaluation order
- Intelligent pattern matching and scoring
