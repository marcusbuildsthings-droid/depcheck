# SKILL.md - depcheck-cli for AI Agents

## Quick Reference

| Command | Purpose | JSON Output |
|---------|---------|-------------|
| `depcheck scan [dir]` | Find dependency files | `--json` |
| `depcheck parse <file>` | Parse dependencies from file | `--json` |
| `depcheck check <file>` | Check for outdated packages | `--json` |
| `depcheck audit [dir]` | Check all files in directory | `--json` |
| `depcheck stats [dir]` | Dependency statistics | `--json` |

## Installation

```bash
pip install depcheck-cli
```

## Core Commands

### 1. Scan for dependency files
```bash
# Basic scan
depcheck scan

# Specific directory
depcheck scan /path/to/project

# JSON output
depcheck scan --json
```

**JSON Schema (scan)**:
```json
{
  "python": ["requirements.txt", "pyproject.toml"],
  "node": ["package.json"],
  "go": ["go.mod"],
  "rust": ["Cargo.toml"],
  "php": ["composer.json"],
  "ruby": ["Gemfile"]
}
```

### 2. Parse dependency file
```bash
# Parse requirements.txt
depcheck parse requirements.txt --json

# Parse package.json
depcheck parse package.json --json

# Parse pyproject.toml
depcheck parse pyproject.toml --json
```

**JSON Schema (parse)**:
```json
[
  {
    "name": "requests",
    "version": "2.25.1",
    "operator": "==",
    "line": 5,
    "raw": "requests==2.25.1"
  }
]
```

### 3. Check for updates
```bash
# Check single file (exit 1 if outdated found)
depcheck check requirements.txt --json

# Only show outdated
depcheck check package.json --only-outdated --json
```

**JSON Schema (check)**:
```json
[
  {
    "name": "requests",
    "current": "2.25.1",
    "latest": "2.31.0",
    "outdated": true,
    "file": "requirements.txt",
    "line": 5
  }
]
```

### 4. Audit entire project
```bash
# Full project audit
depcheck audit --json

# Only outdated packages
depcheck audit --only-outdated --json

# Specific directory
depcheck audit /path/to/project --json
```

**JSON Schema (audit)**:
```json
{
  "requirements.txt": [
    {
      "name": "requests",
      "current": "2.25.1",
      "latest": "2.31.0",
      "outdated": true,
      "file": "requirements.txt"
    }
  ]
}
```

### 5. Dependency statistics
```bash
# Project stats
depcheck stats --json

# Specific directory
depcheck stats /path/to/project --json
```

**JSON Schema (stats)**:
```json
{
  "files_by_language": {
    "python": 2,
    "node": 1
  },
  "total_files": 3,
  "dependencies_by_language": {
    "python": 15,
    "node": 23
  },
  "total_dependencies": 38
}
```

## Supported File Types

| Language | Files | Parsing | Update Check |
|----------|-------|---------|-------------|
| Python | requirements.txt, pyproject.toml, Pipfile | ✅ | ✅ (PyPI) |
| Node.js | package.json | ✅ | ✅ (npm) |
| Go | go.mod | ✅ | ❌ |
| Rust | Cargo.toml | ✅ | ❌ |
| PHP | composer.json | ✅ | ❌ |
| Ruby | Gemfile | ✅ | ❌ |

## Exit Codes

- **0**: Success, no outdated dependencies
- **1**: Outdated dependencies found or error

## Common Patterns

### Check if project has outdated dependencies
```bash
if depcheck audit --only-outdated --json | jq -e 'length > 0' >/dev/null; then
    echo "Outdated dependencies found"
else
    echo "All dependencies up to date"
fi
```

### Get list of outdated package names
```bash
depcheck audit --only-outdated --json | jq -r 'to_entries[] | .value[] | select(.outdated == true) | .name'
```

### Count total dependencies by language
```bash
depcheck stats --json | jq '.dependencies_by_language'
```

### Find Python files with most dependencies
```bash
depcheck audit --json | jq -r 'to_entries[] | select(.key | endswith(".txt") or endswith(".toml")) | "\(.key): \(.value | length)"'
```

## Error Handling

All commands return proper exit codes:
- Use `--json` for structured error information
- Network timeouts handled gracefully
- Invalid file formats reported clearly
- Missing files return appropriate errors

## Performance Notes

- Network calls made to PyPI/npm registries
- Results not cached (fresh on each run)
- Concurrent requests for better performance
- Timeout: 5 seconds per package lookup

## Automation Examples

### CI/CD Pipeline
```bash
# Fail build if outdated dependencies
depcheck audit --only-outdated || exit 1

# Generate dependency report
depcheck audit --json > deps-report.json

# Check specific critical files
depcheck check requirements.txt --only-outdated
```

### Pre-commit Hook
```bash
#!/bin/bash
# Check for outdated deps before commit
if depcheck audit --only-outdated >/dev/null 2>&1; then
    echo "⚠️  Outdated dependencies found. Run 'depcheck audit' for details."
    exit 1
fi
```

### Monitoring Script
```bash
# Daily dependency check
depcheck audit --json | jq '.[] | length' | awk '{sum+=$1} END {print "Total outdated:", sum}'
```

## Integration with Other Tools

### With jq (JSON processing)
```bash
# Get outdated Python packages only
depcheck audit --json | jq '[.[] | .[] | select(.outdated == true and (.file | contains("requirements") or contains(".toml")))]'

# Count by status
depcheck check requirements.txt --json | jq 'group_by(.outdated) | map({status: .[0].outdated, count: length})'
```

### With package managers
```bash
# Generate pip upgrade commands
depcheck check requirements.txt --only-outdated --json | jq -r '.[] | "pip install --upgrade \(.name)==\(.latest)"'

# Generate npm update commands  
depcheck check package.json --only-outdated --json | jq -r '.[] | "npm install \(.name)@\(.latest)"'
```

## Limitations

1. **Update checking**: Only Python (PyPI) and Node.js (npm) supported
2. **Network dependency**: Requires internet for version checking
3. **No caching**: Each run makes fresh API calls
4. **Version parsing**: Complex version constraints may not parse perfectly
5. **Private registries**: Only supports public PyPI/npm registries

## Best Practices

1. **Use `--json` for automation**: Structured output is easier to parse
2. **Check exit codes**: `depcheck audit --only-outdated` returns 1 if outdated found
3. **Combine with other tools**: Use jq for advanced filtering
4. **Regular audits**: Run in CI/CD to catch outdated dependencies early
5. **Filter by language**: Focus on specific ecosystems when needed

---

**💡 This tool is optimized for AI agent consumption with consistent JSON schemas and predictable behavior.**