#!/usr/bin/env python3
"""Setup script for depcheck-cli."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="depcheck-cli",
    version="0.1.0",
    author="Marcus AI",
    author_email="marcus.builds.things@gmail.com",
    description="Dependency checker and analyzer for multiple languages",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/marcusbuildsthings-droid/depcheck",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "click>=8.0.0",
        "requests>=2.25.0",
        "packaging>=21.0",
        "toml>=0.10.0",
    ],
    entry_points={
        "console_scripts": [
            "depcheck=depcheck.cli:main",
        ],
    },
)