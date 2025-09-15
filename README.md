# CODEOWNERS Rule Optimizer

A Python script that helps you order your CODEOWNERS rules correctly based on how Sentry evaluates them.

## Why This Matters

Sentry processes CODEOWNERS rules in **reverse order** (last matching rule wins). This means:

- **Most specific patterns should come LAST** in your CODEOWNERS file
- **Most general patterns should come FIRST** in your CODEOWNERS file

## The Problem

Consider this poorly ordered CODEOWNERS file:

```bash
# BAD ORDER - Most specific first
src/components/Button.tsx @ui-team
src/components/ @frontend-team
src/ @full-stack-team
* @general-team
```

With a stack trace containing `src/components/Button.tsx`, Sentry would:
1. Check `src/components/Button.tsx` ✅ matches → `@ui-team`
2. Check `src/components/` ✅ matches → `@frontend-team`
3. Check `src/` ✅ matches → `@full-stack-team`
4. Check `*` ✅ matches → `@general-team`

**Result**: `@general-team` wins (the last rule), even though `@ui-team` is more specific!

## The Solution

Order your rules from **general to specific**:

```bash
# GOOD ORDER - Most general first
* @general-team
src/ @full-stack-team
src/components/ @frontend-team
src/components/Button.tsx @ui-team
```

Now with the same stack trace:
1. Check `*` ✅ matches → `@general-team`
2. Check `src/` ✅ matches → `@full-stack-team`
3. Check `src/components/` ✅ matches → `@frontend-team`
4. Check `src/components/Button.tsx` ✅ matches → `@ui-team`

**Result**: `@ui-team` wins (the most specific rule)!

## Usage

### Basic Usage

```bash
# Optimize your CODEOWNERS file
python codeowners_optimizer.py --input CODEOWNERS

# Dry run to see what would change
python codeowners_optimizer.py --input CODEOWNERS --dry-run

# Validate your file without optimizing
python codeowners_optimizer.py --input CODEOWNERS --validate
```

### Advanced Usage

```bash
# Specify input and output files
python codeowners_optimizer.py --input CODEOWNERS --output CODEOWNERS.optimized

# Show help
python codeowners_optimizer.py --help
```

## Features

- ✅ **Smart Ordering**: Orders rules from general to specific
- ✅ **Preserves Comments**: Keeps all comments and empty lines
- ✅ **Validation**: Checks for syntax errors and common issues
- ✅ **Dry Run Mode**: See changes before applying them
- ✅ **Specificity Scoring**: Uses intelligent scoring to determine rule specificity
- ✅ **Handles All Syntax**: Supports negated patterns, character classes, etc.

## Specificity Scoring

The script uses a sophisticated scoring system to determine rule specificity:

| Pattern Type | Score | Example |
|-------------|-------|---------|
| Exact files | 1000 | `Button.tsx` |
| File extensions | 900 | `*.tsx` |
| Specific directories | 800 | `/src/components/` |
| Single wildcards | 400 | `src/*.tsx` |
| Double wildcards | 300 | `src/**/*.tsx` |
| Catch-all | 100 | `*` |

## Example

### Before (Poorly Ordered)
```bash
# Specific patterns first - BAD!
src/components/Button.tsx @ui-team
src/components/ @frontend-team
src/ @full-stack-team
* @general-team
```

### After (Optimized)
```bash
# General patterns first - GOOD!
* @general-team
src/ @full-stack-team
src/components/ @frontend-team
src/components/Button.tsx @ui-team
```

## How Sentry Evaluates Rules

1. **All stack trace frames** are checked against **each rule**
2. Rules are processed in **reverse order** (last rule wins)
3. **Code owners** are evaluated before **ownership rules**
4. The **last matching rule** determines the assignment

## Best Practices

1. **Order from general to specific**: `*` → `src/` → `src/components/` → `src/components/Button.tsx`
2. **Use specific patterns**: Prefer `src/components/Button.tsx` over `src/components/`
3. **Group related rules**: Keep similar patterns together
4. **Test your rules**: Use the validation feature to catch issues
5. **Use dry-run first**: Always preview changes before applying them

## Troubleshooting

### Common Issues

**Issue**: "Pattern contains invalid characters"
**Solution**: Check for spaces, `!`, or `#` in your patterns

**Issue**: "No owners specified"
**Solution**: Make sure each rule has at least one owner

**Issue**: "Invalid pattern syntax"
**Solution**: Check for balanced brackets `[]` and valid wildcards

### Getting Help

Run with `--help` to see all available options:

```bash
python codeowners_optimizer.py --help
```

## License

This script is provided as-is for educational and practical purposes.
