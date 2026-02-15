#!/usr/bin/env python3
"""Dependency checker CLI."""

import json
import os
import re
import sys
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union
import click
import requests
from packaging import version as pkg_version
import toml


class DepChecker:
    """Main dependency checker class."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'depcheck-cli/0.1.0'})
    
    def find_dependency_files(self, directory: str) -> Dict[str, List[str]]:
        """Find dependency files in directory."""
        found = {
            'python': [],
            'node': [],
            'go': [],
            'rust': [],
            'php': [],
            'ruby': []
        }
        
        for root, dirs, files in os.walk(directory):
            # Skip common ignore directories
            dirs[:] = [d for d in dirs if d not in {'.git', '__pycache__', 'node_modules', 'venv', '.venv', 'target'}]
            
            for file in files:
                path = os.path.join(root, file)
                
                if file in ('requirements.txt', 'requirements-dev.txt', 'requirements-test.txt'):
                    found['python'].append(path)
                elif file == 'pyproject.toml':
                    found['python'].append(path)
                elif file == 'Pipfile':
                    found['python'].append(path)
                elif file == 'package.json':
                    found['node'].append(path)
                elif file == 'go.mod':
                    found['go'].append(path)
                elif file == 'Cargo.toml':
                    found['rust'].append(path)
                elif file == 'composer.json':
                    found['php'].append(path)
                elif file in ('Gemfile', 'gemspec'):
                    found['ruby'].append(path)
        
        # Filter out empty lists
        return {k: v for k, v in found.items() if v}
    
    def parse_python_requirements(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse Python requirements file."""
        deps = []
        
        if file_path.endswith('pyproject.toml'):
            return self._parse_pyproject_toml(file_path)
        elif file_path.endswith('Pipfile'):
            return self._parse_pipfile(file_path)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    # Remove inline comments
                    if '#' in line:
                        line = line.split('#')[0].strip()
                    
                    # Parse package==version or package>=version
                    match = re.match(r'^([a-zA-Z0-9_-]+)([><=!]+)([^,\s]+)', line)
                    if match:
                        name, op, ver = match.groups()
                        deps.append({
                            'name': name.lower(),
                            'version': ver,
                            'operator': op,
                            'line': line_num,
                            'raw': line
                        })
                    else:
                        # Just package name
                        match = re.match(r'^([a-zA-Z0-9_-]+)', line)
                        if match:
                            deps.append({
                                'name': match.group(1).lower(),
                                'version': None,
                                'operator': None,
                                'line': line_num,
                                'raw': line
                            })
        except Exception as e:
            click.echo(f"Error parsing {file_path}: {e}", err=True)
        
        return deps
    
    def _parse_pyproject_toml(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse pyproject.toml file."""
        deps = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = toml.load(f)
            
            # Get dependencies from different sections
            sections = []
            if 'project' in data and 'dependencies' in data['project']:
                sections.extend(data['project']['dependencies'])
            if 'tool' in data and 'poetry' in data['tool'] and 'dependencies' in data['tool']['poetry']:
                sections.extend(data['tool']['poetry']['dependencies'].keys())
            
            for dep in sections:
                if isinstance(dep, str):
                    # Parse "package>=1.0.0" format
                    match = re.match(r'^([a-zA-Z0-9_-]+)([><=!]+)([^,\s]+)', dep)
                    if match:
                        name, op, ver = match.groups()
                        deps.append({
                            'name': name.lower(),
                            'version': ver,
                            'operator': op,
                            'line': 0,
                            'raw': dep
                        })
                    else:
                        deps.append({
                            'name': dep.lower(),
                            'version': None,
                            'operator': None,
                            'line': 0,
                            'raw': dep
                        })
        except Exception as e:
            click.echo(f"Error parsing {file_path}: {e}", err=True)
        
        return deps
    
    def _parse_pipfile(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse Pipfile."""
        deps = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = toml.load(f)
            
            for section in ['packages', 'dev-packages']:
                if section in data:
                    for name, ver_spec in data[section].items():
                        if isinstance(ver_spec, str):
                            deps.append({
                                'name': name.lower(),
                                'version': ver_spec,
                                'operator': '==',
                                'line': 0,
                                'raw': f"{name} = \"{ver_spec}\""
                            })
                        elif isinstance(ver_spec, dict) and 'version' in ver_spec:
                            deps.append({
                                'name': name.lower(),
                                'version': ver_spec['version'],
                                'operator': '==',
                                'line': 0,
                                'raw': f"{name} = {{version = \"{ver_spec['version']}\"}}"
                            })
        except Exception as e:
            click.echo(f"Error parsing {file_path}: {e}", err=True)
        
        return deps
    
    def parse_node_packagejson(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse Node.js package.json file."""
        deps = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for section in ['dependencies', 'devDependencies']:
                if section in data:
                    for name, version in data[section].items():
                        # Remove ^ or ~ prefixes
                        clean_version = re.sub(r'^[~^]', '', version)
                        deps.append({
                            'name': name.lower(),
                            'version': clean_version,
                            'operator': '>=',
                            'line': 0,
                            'raw': f'"{name}": "{version}"',
                            'section': section
                        })
        except Exception as e:
            click.echo(f"Error parsing {file_path}: {e}", err=True)
        
        return deps
    
    def check_python_updates(self, deps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check for Python package updates."""
        results = []
        
        for dep in deps:
            try:
                # Get package info from PyPI
                url = f"https://pypi.org/pypi/{dep['name']}/json"
                response = self.session.get(url, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    latest_version = data['info']['version']
                    
                    current = dep.get('version')
                    if current:
                        try:
                            if pkg_version.parse(latest_version) > pkg_version.parse(current):
                                results.append({
                                    'name': dep['name'],
                                    'current': current,
                                    'latest': latest_version,
                                    'outdated': True,
                                    'file': dep.get('file', ''),
                                    'line': dep.get('line', 0)
                                })
                            else:
                                results.append({
                                    'name': dep['name'],
                                    'current': current,
                                    'latest': latest_version,
                                    'outdated': False,
                                    'file': dep.get('file', ''),
                                    'line': dep.get('line', 0)
                                })
                        except Exception:
                            # Version parsing failed
                            results.append({
                                'name': dep['name'],
                                'current': current,
                                'latest': latest_version,
                                'outdated': None,
                                'file': dep.get('file', ''),
                                'line': dep.get('line', 0)
                            })
                    else:
                        # No version specified
                        results.append({
                            'name': dep['name'],
                            'current': 'unspecified',
                            'latest': latest_version,
                            'outdated': None,
                            'file': dep.get('file', ''),
                            'line': dep.get('line', 0)
                        })
                        
            except requests.RequestException:
                # API call failed
                results.append({
                    'name': dep['name'],
                    'current': dep.get('version', 'unknown'),
                    'latest': 'unknown',
                    'outdated': None,
                    'file': dep.get('file', ''),
                    'line': dep.get('line', 0),
                    'error': 'API unavailable'
                })
        
        return results
    
    def check_node_updates(self, deps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check for Node.js package updates."""
        results = []
        
        for dep in deps:
            try:
                # Get package info from npm
                url = f"https://registry.npmjs.org/{dep['name']}"
                response = self.session.get(url, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    latest_version = data.get('dist-tags', {}).get('latest', 'unknown')
                    
                    current = dep.get('version')
                    if current and latest_version != 'unknown':
                        try:
                            if pkg_version.parse(latest_version) > pkg_version.parse(current):
                                results.append({
                                    'name': dep['name'],
                                    'current': current,
                                    'latest': latest_version,
                                    'outdated': True,
                                    'file': dep.get('file', ''),
                                    'section': dep.get('section', '')
                                })
                            else:
                                results.append({
                                    'name': dep['name'],
                                    'current': current,
                                    'latest': latest_version,
                                    'outdated': False,
                                    'file': dep.get('file', ''),
                                    'section': dep.get('section', '')
                                })
                        except Exception:
                            results.append({
                                'name': dep['name'],
                                'current': current,
                                'latest': latest_version,
                                'outdated': None,
                                'file': dep.get('file', ''),
                                'section': dep.get('section', '')
                            })
                        
            except requests.RequestException:
                results.append({
                    'name': dep['name'],
                    'current': dep.get('version', 'unknown'),
                    'latest': 'unknown',
                    'outdated': None,
                    'file': dep.get('file', ''),
                    'section': dep.get('section', ''),
                    'error': 'API unavailable'
                })
        
        return results


@click.group()
@click.version_option(version='0.1.0')
def cli():
    """Dependency checker and analyzer for multiple languages."""
    pass


@cli.command()
@click.argument('directory', default='.')
@click.option('--json', 'output_json', is_flag=True, help='Output in JSON format')
def scan(directory, output_json):
    """Scan directory for dependency files."""
    checker = DepChecker()
    found = checker.find_dependency_files(directory)
    
    if output_json:
        click.echo(json.dumps(found, indent=2))
    else:
        if not found:
            click.echo("No dependency files found.")
            return
        
        for lang, files in found.items():
            click.echo(f"📦 {lang.title()}:")
            for file in files:
                rel_path = os.path.relpath(file, directory)
                click.echo(f"  • {rel_path}")
        click.echo()


@cli.command()
@click.argument('file_path')
@click.option('--json', 'output_json', is_flag=True, help='Output in JSON format')
def parse(file_path, output_json):
    """Parse a dependency file and show dependencies."""
    checker = DepChecker()
    
    if not os.path.exists(file_path):
        click.echo(f"Error: File {file_path} not found", err=True)
        return
    
    # Determine file type and parse
    filename = os.path.basename(file_path)
    deps = []
    
    if filename in ('requirements.txt', 'requirements-dev.txt', 'requirements-test.txt') or \
       filename.endswith(('pyproject.toml', 'Pipfile')):
        deps = checker.parse_python_requirements(file_path)
    elif filename == 'package.json':
        deps = checker.parse_node_packagejson(file_path)
    else:
        click.echo(f"Error: Unsupported file type: {filename}", err=True)
        return
    
    if output_json:
        click.echo(json.dumps(deps, indent=2))
    else:
        if not deps:
            click.echo("No dependencies found.")
            return
        
        click.echo(f"📄 Dependencies in {file_path}:")
        click.echo()
        for dep in deps:
            version_info = f" ({dep['version']})" if dep['version'] else ""
            line_info = f" (line {dep['line']})" if dep['line'] else ""
            click.echo(f"  • {dep['name']}{version_info}{line_info}")
        
        click.echo(f"\nTotal: {len(deps)} dependencies")


@cli.command()
@click.argument('file_path')
@click.option('--json', 'output_json', is_flag=True, help='Output in JSON format')
@click.option('--only-outdated', is_flag=True, help='Show only outdated packages')
def check(file_path, output_json, only_outdated):
    """Check for outdated dependencies."""
    checker = DepChecker()
    
    if not os.path.exists(file_path):
        click.echo(f"Error: File {file_path} not found", err=True)
        return
    
    # Parse dependencies
    filename = os.path.basename(file_path)
    if filename in ('requirements.txt', 'requirements-dev.txt', 'requirements-test.txt') or \
       filename.endswith(('pyproject.toml', 'Pipfile')):
        deps = checker.parse_python_requirements(file_path)
        # Add file info to deps
        for dep in deps:
            dep['file'] = file_path
        results = checker.check_python_updates(deps)
    elif filename == 'package.json':
        deps = checker.parse_node_packagejson(file_path)
        for dep in deps:
            dep['file'] = file_path
        results = checker.check_node_updates(deps)
    else:
        click.echo(f"Error: Unsupported file type: {filename}", err=True)
        return
    
    if only_outdated:
        results = [r for r in results if r.get('outdated') is True]
    
    if output_json:
        click.echo(json.dumps(results, indent=2))
    else:
        if not results:
            if only_outdated:
                click.echo("✅ All dependencies are up to date!")
            else:
                click.echo("No dependencies found.")
            return
        
        click.echo(f"🔍 Dependency Status for {file_path}:")
        click.echo()
        
        outdated_count = sum(1 for r in results if r.get('outdated') is True)
        uptodate_count = sum(1 for r in results if r.get('outdated') is False)
        unknown_count = len(results) - outdated_count - uptodate_count
        
        for result in results:
            name = result['name']
            current = result['current']
            latest = result['latest']
            
            if result.get('outdated') is True:
                status = "🔶 OUTDATED"
            elif result.get('outdated') is False:
                status = "✅ UP-TO-DATE"
            else:
                status = "❓ UNKNOWN"
            
            if result.get('error'):
                status += f" ({result['error']})"
            
            click.echo(f"  {status:<12} {name:<30} {current:<15} → {latest}")
        
        click.echo()
        click.echo(f"Summary: {outdated_count} outdated, {uptodate_count} up-to-date, {unknown_count} unknown")
        
        if outdated_count > 0:
            sys.exit(1)  # Non-zero exit for CI/CD


@cli.command()
@click.argument('directory', default='.')
@click.option('--json', 'output_json', is_flag=True, help='Output in JSON format')
@click.option('--only-outdated', is_flag=True, help='Show only outdated packages')
def audit(directory, output_json, only_outdated):
    """Audit all dependency files in directory."""
    checker = DepChecker()
    found = checker.find_dependency_files(directory)
    
    if not found:
        click.echo("No dependency files found.")
        return
    
    all_results = {}
    total_outdated = 0
    
    for lang, files in found.items():
        for file_path in files:
            # Parse dependencies
            if lang == 'python':
                deps = checker.parse_python_requirements(file_path)
                for dep in deps:
                    dep['file'] = file_path
                results = checker.check_python_updates(deps)
            elif lang == 'node':
                deps = checker.parse_node_packagejson(file_path)
                for dep in deps:
                    dep['file'] = file_path
                results = checker.check_node_updates(deps)
            else:
                continue  # Skip unsupported languages for now
            
            if only_outdated:
                results = [r for r in results if r.get('outdated') is True]
            
            all_results[file_path] = results
            total_outdated += sum(1 for r in results if r.get('outdated') is True)
    
    if output_json:
        click.echo(json.dumps(all_results, indent=2))
    else:
        if not any(all_results.values()):
            if only_outdated:
                click.echo("✅ All dependencies are up to date across all files!")
            else:
                click.echo("No dependencies found.")
            return
        
        for file_path, results in all_results.items():
            if not results:
                continue
                
            rel_path = os.path.relpath(file_path, directory)
            click.echo(f"📄 {rel_path}:")
            
            for result in results:
                name = result['name']
                current = result['current']
                latest = result['latest']
                
                if result.get('outdated') is True:
                    status = "🔶"
                elif result.get('outdated') is False:
                    status = "✅"
                else:
                    status = "❓"
                
                click.echo(f"  {status} {name:<25} {current:<12} → {latest}")
            
            click.echo()
        
        click.echo(f"Total outdated dependencies: {total_outdated}")
        
        if total_outdated > 0:
            sys.exit(1)  # Non-zero exit for CI/CD


@cli.command()
@click.argument('directory', default='.')
@click.option('--json', 'output_json', is_flag=True, help='Output in JSON format')
def stats(directory, output_json):
    """Show dependency statistics for directory."""
    checker = DepChecker()
    found = checker.find_dependency_files(directory)
    
    stats_data = {
        'files_by_language': {},
        'total_files': 0,
        'dependencies_by_language': {},
        'total_dependencies': 0
    }
    
    for lang, files in found.items():
        stats_data['files_by_language'][lang] = len(files)
        stats_data['total_files'] += len(files)
        
        total_deps = 0
        for file_path in files:
            if lang == 'python':
                deps = checker.parse_python_requirements(file_path)
            elif lang == 'node':
                deps = checker.parse_node_packagejson(file_path)
            else:
                deps = []
            
            total_deps += len(deps)
        
        stats_data['dependencies_by_language'][lang] = total_deps
        stats_data['total_dependencies'] += total_deps
    
    if output_json:
        click.echo(json.dumps(stats_data, indent=2))
    else:
        click.echo(f"📊 Dependency Statistics for {directory}")
        click.echo()
        
        click.echo("Files by language:")
        for lang, count in stats_data['files_by_language'].items():
            click.echo(f"  {lang.title():<10} {count:>3} files")
        
        click.echo()
        click.echo("Dependencies by language:")
        for lang, count in stats_data['dependencies_by_language'].items():
            click.echo(f"  {lang.title():<10} {count:>3} packages")
        
        click.echo()
        click.echo(f"Total: {stats_data['total_files']} files, {stats_data['total_dependencies']} dependencies")


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()