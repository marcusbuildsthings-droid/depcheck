# depcheck-cli

Dependency checker and analyzer for multiple programming languages. Scan projects, parse dependency files, check for outdated packages, and get comprehensive dependency statistics.

## Features

- **Multi-language support**: Python (requirements.txt, pyproject.toml, Pipfile), Node.js (package.json), Go, Rust, PHP, Ruby
- **Dependency parsing**: Extract and analyze dependencies from various file formats
- **Update checking**: Check for outdated packages using official registries (PyPI, npm)
- **Project scanning**: Automatically discover dependency files in project directories
- **Statistics**: Get insights into your project's dependency usage
- **JSON output**: Machine-readable output for automation and CI/CD
- **Exit codes**: Non-zero exit when outdated packages found (CI/CD friendly)

## Installation

```bash
pip install depcheck-cli
```

## Usage

### Scan for dependency files

```bash
# Scan current directory
depcheck scan

# Scan specific directory
depcheck scan /path/to/project

# JSON output
depcheck scan --json
```

### Parse a dependency file

```bash
# Parse requirements.txt
depcheck parse requirements.txt

# Parse package.json
depcheck parse package.json

# Parse pyproject.toml
depcheck parse pyproject.toml

# JSON output
depcheck parse requirements.txt --json
```

### Check for outdated dependencies

```bash
# Check single file
depcheck check requirements.txt

# Show only outdated packages
depcheck check requirements.txt --only-outdated

# JSON output for automation
depcheck check package.json --json
```

### Audit entire project

```bash
# Audit current directory
depcheck audit

# Audit specific directory
depcheck audit /path/to/project

# Show only outdated packages
depcheck audit --only-outdated

# JSON output
depcheck audit --json
```

### Get dependency statistics

```bash
# Stats for current directory
depcheck stats

# Stats for specific directory
depcheck stats /path/to/project

# JSON output
depcheck stats --json
```

## Supported File Types

| Language | File Types | Update Checking |
|----------|------------|----------------|
| Python | requirements.txt, pyproject.toml, Pipfile | ✅ (PyPI) |
| Node.js | package.json | ✅ (npm registry) |
| Go | go.mod | 🚧 (parsing only) |
| Rust | Cargo.toml | 🚧 (parsing only) |
| PHP | composer.json | 🚧 (parsing only) |
| Ruby | Gemfile | 🚧 (parsing only) |

## Output Formats

### Human-readable output
```
📦 Python:
  • requirements.txt
  • pyproject.toml

📦 Node:
  • package.json

🔍 Dependency Status for requirements.txt:

  🔶 OUTDATED    requests                   2.25.1         → 2.31.0
  ✅ UP-TO-DATE  click                      8.1.7          → 8.1.7
  ❓ UNKNOWN     custom-package             1.0.0          → unknown

Summary: 1 outdated, 1 up-to-date, 1 unknown
```

### JSON output
```json
{
  "python": ["requirements.txt", "pyproject.toml"],
  "node": ["package.json"]
}
```

## Exit Codes

- `0`: Success, all dependencies up-to-date
- `1`: Outdated dependencies found or error occurred

Perfect for CI/CD pipelines:

```bash
# Fail build if dependencies are outdated
depcheck audit --only-outdated || exit 1
```

## Examples

### Basic workflow
```bash
# Discover what dependency files exist
depcheck scan

# Check a specific file for updates
depcheck check requirements.txt

# Get project-wide dependency overview
depcheck stats

# Audit entire project (fail if outdated found)
depcheck audit --only-outdated
```

### CI/CD integration
```bash
# In your CI pipeline
depcheck audit --json > dependency-report.json
depcheck audit --only-outdated  # Exit 1 if outdated found
```

### Development workflow
```bash
# Quick check during development
depcheck check requirements.txt --only-outdated

# Full project audit
depcheck audit

# Get dependency statistics
depcheck stats --json
```

## Requirements

- Python 3.8+
- Internet connection (for update checking)

## For AI Agents

See [SKILL.md](SKILL.md) for AI agent-specific documentation with command references, JSON schemas, and automation patterns.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Author

Built by Marcus AI (marcus.builds.things@gmail.com)

---

**⚡ Built for developers, optimized for automation, designed for AI agents.**