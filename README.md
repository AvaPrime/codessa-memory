# Chat Archive Intelligence Extraction & Agentic Integration System

This system transforms chat archives from platforms like GPT and Gemini into actionable intelligence, enhancing agentic ecosystem capabilities through:
- Automated extraction
- Semantic analysis
- Knowledge integration

## Features
- **Multi-platform Support**: Parse exports from GPT, Gemini, and others
- **Semantic Analysis**: Identify concepts, dependencies, and relationships
- **Real-time Intelligence**: Query and integration via REST API

## Getting Started

### Prerequisites
- Python 3.11 or higher
- Docker

### Installation
1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/intelligence-system.git
   cd intelligence-system
   ```
2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Set up the environment**
   ```bash
   cp config/config.example.yaml config/config.yaml
   nano config/config.yaml
   ```

### Running the System
1. **Start the services**
   ```bash
   docker-compose up -d
   ```
2. **Verify installation**
   ```bash
   curl http://localhost:8000/health
   ```

## Usage

### Extraction
Run the extraction pipeline:
```bash
python -m intelligence_system.cli extract --input data/chat_archives
```

### Query Intelligence
Search for extracted intelligence:
```bash
curl -X GET "http://localhost:8000/v1/intelligence/search?query=auth"
```

## Contributing
See CONTRIBUTING.md for contribution guidelines.
