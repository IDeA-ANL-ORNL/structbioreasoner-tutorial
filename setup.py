#!/usr/bin/env python3
"""
StructBioReasoner Tutorial - Setup
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="structbioreasoner-tutorial",
    version="1.0.0",
    author="Argonne National Laboratory",
    author_email="your-email@anl.gov",
    description="Tutorial materials for StructBioReasoner protein engineering system",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/structbioreasoner-tutorial",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Bio-Informatics",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "python-dotenv>=0.19.0",
        "requests>=2.25.0",
        "biopython>=1.79",
        "matplotlib>=3.5.0",
    ],
    extras_require={
        "openai": ["openai>=1.0.0"],
        "gemini": ["google-generativeai>=0.3.0"],
        "all": [
            "openai>=1.0.0",
            "google-generativeai>=0.3.0",
            "seaborn>=0.11.0",
            "pandas>=1.3.0",
        ],
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "sbr-check-backends=scripts.llm_backends:main",
        ],
    },
)
