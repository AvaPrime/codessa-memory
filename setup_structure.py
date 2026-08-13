#!/usr/bin/env python3
"""
Setup script to create the complete directory structure for the
Chat Archive Intelligence Extraction & Agentic Integration System
"""

import os
from pathlib import Path

def create_directory_structure():
    """Create the complete project directory structure"""
    
    directories = [
        # Core application
        "intelligence_system",
        "intelligence_system/core",
        "intelligence_system/extraction",
        "intelligence_system/semantic",
        "intelligence_system/storage",
        "intelligence_system/api",
        "intelligence_system/agents",
        "intelligence_system/utils",
        
        # Data processing
        "intelligence_system/parsers",
        "intelligence_system/parsers/gpt",
        "intelligence_system/parsers/gemini",
        "intelligence_system/parsers/claude",
        
        # Configuration
        "config",
        "config/environments",
        
        # Documentation
        "docs",
        "docs/guides",
        "docs/api",
        
        # Tests
        "tests",
        "tests/unit",
        "tests/integration", 
        "tests/e2e",
        "tests/performance",
        
        # Scripts
        "scripts",
        "scripts/deployment",
        "scripts/maintenance",
        
        # Data directories
        "data",
        "data/chat_archives",
        "data/processed",
        "data/models",
        
        # Docker and deployment
        "docker",
        "k8s",
        
        # Examples
        "examples",
        "examples/agents",
        "examples/extraction",
        
        # Logs
        "logs",
        
        # Static assets
        "static",
        "static/dashboard"
    ]
    
    base_path = Path(".")
    
    for directory in directories:
        dir_path = base_path / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"Created: {directory}")
        
        # Create __init__.py for Python packages
        if directory.startswith("intelligence_system") and "/" in directory:
            init_file = dir_path / "__init__.py"
            init_file.touch()
    
    print(f"\nDirectory structure created successfully!")
    print(f"Total directories: {len(directories)}")

if __name__ == "__main__":
    create_directory_structure()
