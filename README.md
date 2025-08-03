# Multi-Agent Research Paper Analysis Platform

A comprehensive platform for analyzing research papers using specialized AI agents. This platform enables users to search, upload, analyze, and extract insights from academic papers through a multi-agent system.

## Features

- **Paper Search & Upload**: Find papers from ArXiv, Semantic Scholar, and other sources or upload your own PDFs
- **Multi-Agent Analysis**: Specialized agents for different analysis tasks
  - **Orchestrator Agent**: Coordinates workflows between specialized agents
  - **Research Agent**: Searches for relevant papers and information
  - **Analysis Agent**: Performs in-depth analysis of methodologies and contributions
  - **Summarization Agent**: Generates concise summaries at different detail levels
  - **Code & LaTeX Agent**: Extracts and explains code snippets and mathematical formulas
  - **Embedding Agent**: Creates vector embeddings for semantic search and similarity analysis
- **Custom Workflows**: Create and save custom analysis workflows
- **Semantic Search**: Find related papers and concepts using vector embeddings
- **Multi-Provider Support**: Works with various AI providers (Groq, Together AI, NVIDIA, Google, etc.)

## System Architecture

### Backend

- **FastAPI**: High-performance API framework
- **LangChain & LangGraph**: For agent orchestration and workflows
- **ChromaDB**: Vector database for embeddings
- **PostgreSQL**: Relational database for structured data
- **Celery & Redis**: Task queue for asynchronous processing

### Frontend (Planned)

- **React**: UI framework
- **Tailwind CSS**: Styling
- **React Flow**: For workflow visualization and editing

## Setup Instructions

### Prerequisites

- Python 3.10+
- PostgreSQL (optional, falls back to SQLite)
- Redis (optional, for task queue)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/research-paper-analysis-platform.git
   cd research-paper-analysis-platform
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.template .env
   # Edit .env with your API keys and configuration
   ```

5. Start the server:
   ```bash
   cd backend
   uvicorn api.main:app --reload
   ```

6. Access the API documentation at `http://localhost:8000/docs`

## API Endpoints

### Papers
- `GET /api/papers/search`: Search for papers by keyword, author, or date
- `POST /api/papers/upload`: Upload a paper PDF
- `POST /api/papers/{paper_id}/analyze`: Analyze a paper
- `GET /api/papers/{paper_id}`: Get paper details

### Workflows
- `GET /api/workflows`: List all workflows
- `POST /api/workflows`: Create a new workflow
- `GET /api/workflows/{workflow_id}`: Get workflow details
- `PUT /api/workflows/{workflow_id}`: Update a workflow
- `DELETE /api/workflows/{workflow_id}`: Delete a workflow
- `POST /api/workflows/{workflow_id}/execute`: Execute a workflow
- `GET /api/workflows/templates`: Get predefined workflow templates

### Agents
- `GET /api/agents`: List all agents
- `GET /api/agents/{agent_id}`: Get agent details
- `POST /api/agents/{agent_id}/execute`: Execute an agent
- `GET /api/agents/providers/status`: Get status of all agent providers

## Environment Variables

See `.env.template` for all available configuration options.

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit your changes: `git commit -m 'Add some feature'`
4. Push to the branch: `git push origin feature-name`
5. Submit a pull request

## License

MIT