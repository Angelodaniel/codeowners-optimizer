#!/usr/bin/env python3
"""
Setup script for CODEOWNERS Optimizer
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="codeowners-optimizer",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Optimize CODEOWNERS file ordering for Sentry evaluation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/codeowners-optimizer",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Tools",
        "Topic :: Software Development :: Version Control",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "codeowners-optimizer=codeowners_optimizer:main",
        ],
    },
    keywords="codeowners, sentry, optimization, git, github, gitlab",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/codeowners-optimizer/issues",
        "Source": "https://github.com/yourusername/codeowners-optimizer",
        "Documentation": "https://github.com/yourusername/codeowners-optimizer#readme",
    },
)
