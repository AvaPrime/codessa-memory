# Chat Archive Intelligence Extraction & Agentic Integration System
# SPDX-License-Identifier: MIT

from setuptools import setup, find_packages

setup(
    name="intelligence-system",
    version="1.0.0",
    author="Intelligence System Team",
    author_email="team@intelligence-system.local",
    description="A system for extracting actionable intelligence from chat archives",
    long_description=open('README.md').read(),
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/intelligence-system",
    packages=find_packages(exclude=["tests*", "scripts*", "docs*", "examples*"])),
    classifiers=[
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.11",
    install_requires=[
        "fastapi",
        "uvicorn",
        "spacy",
        "transformers",
        "faiss-cpu",
        "pinecone-client",
        "redis",
        "neo4j",
        "requests",
        "websockets",
        "pyyaml"
    ],
    extras_require={
        "dev": [
            "pytest",
            "pytest-cov",
            "flake8",
            "black",
            "mypy",
            "sphinx"
        ],
    },
    package_data={
        "intelligence_system": ["py.typed"],
    }
)
