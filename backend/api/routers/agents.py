from fastapi import APIRouter, HTTPException, Depends, Body
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Models
class AgentCapability(BaseModel):
    name: str
    description: str
    parameters: Optional[Dict[str, Any]] = None

class AgentProvider(BaseModel):
    name: str
    model: str
    is_primary: bool
    rate_limit: Optional[int] = None
    daily_limit: Optional[int] = None
    credits: Optional[float] = None

class Agent(BaseModel):
    id: str
    name: str
    description: str
    type: str  # search, analyze, summarize, etc.
    capabilities: List[AgentCapability]
    providers: List[AgentProvider]
    icon: Optional[str] = None

class AgentRequest(BaseModel):
    agent_id: str
    capability: str
    parameters: Dict[str, Any]

class AgentResponse(BaseModel):
    agent_id: str
    capability: str
    result: Any
    provider_used: str

# Endpoints
@router.get("/", response_model=List[Agent])
async def list_agents():
    """List all available agents"""
    try:
        # Retrieve agents from configuration
        logger.info("Retrieving all agents")
        
        # Create agents based on the project requirements
        orchestrator = Agent(
            id="orchestrator",
            name="Orchestrator Agent",
            description="Coordinates workflow execution and distributes tasks",
            type="orchestrator",
            capabilities=[
                AgentCapability(
                    name="coordinate_workflow",
                    description="Coordinates the execution of a workflow",
                    parameters={"workflow_id": "string"}
                ),
                AgentCapability(
                    name="distribute_tasks",
                    description="Distributes tasks to other agents",
                    parameters={"tasks": "array"}
                )
            ],
            providers=[
                AgentProvider(
                    name="groq",
                    model="mixtral-8x7b",
                    is_primary=True,
                    rate_limit=30
                ),
                AgentProvider(
                    name="google",
                    model="gemini-1.5-flash",
                    is_primary=False,
                    rate_limit=60
                )
            ],
            icon="orchestrator.svg"
        )
        
        search = Agent(
            id="search",
            name="Research & Search Agent",
            description="Searches for papers and performs web research",
            type="search",
            capabilities=[
                AgentCapability(
                    name="search_papers",
                    description="Searches for papers across various sources",
                    parameters={"query": "string", "source": "string"}
                ),
                AgentCapability(
                    name="web_research",
                    description="Performs web research on a topic",
                    parameters={"topic": "string"}
                )
            ],
            providers=[
                AgentProvider(
                    name="perplexity",
                    model="api",
                    is_primary=True,
                    daily_limit=5
                ),
                AgentProvider(
                    name="tavily",
                    model="api",
                    is_primary=False,
                    daily_limit=1000
                ),
                AgentProvider(
                    name="serpapi",
                    model="api",
                    is_primary=False,
                    daily_limit=100
                )
            ],
            icon="search.svg"
        )
        
        analysis = Agent(
            id="analysis",
            name="Deep Analysis Agent",
            description="Performs deep analysis of research papers",
            type="analyze",
            capabilities=[
                AgentCapability(
                    name="methodology_analysis",
                    description="Analyzes the methodology of a paper",
                    parameters={"paper_id": "string"}
                ),
                AgentCapability(
                    name="reasoning_analysis",
                    description="Analyzes the reasoning in a paper",
                    parameters={"paper_id": "string"}
                )
            ],
            providers=[
                AgentProvider(
                    name="nvidia",
                    model="llama-3.1-70b",
                    is_primary=True,
                    daily_limit=1000
                ),
                AgentProvider(
                    name="together",
                    model="deepseek-67b",
                    is_primary=False,
                    credits=25
                )
            ],
            icon="analysis.svg"
        )
        
        summarization = Agent(
            id="summarization",
            name="Summarization Agent",
            description="Creates summaries and extracts key points from papers",
            type="summarize",
            capabilities=[
                AgentCapability(
                    name="quick_summary",
                    description="Creates a quick summary of a paper",
                    parameters={"paper_id": "string"}
                ),
                AgentCapability(
                    name="key_points",
                    description="Extracts key points from a paper",
                    parameters={"paper_id": "string"}
                )
            ],
            providers=[
                AgentProvider(
                    name="groq",
                    model="llama-3.1-8b",
                    is_primary=True,
                    rate_limit=30
                ),
                AgentProvider(
                    name="google",
                    model="gemini-flash",
                    is_primary=False,
                    rate_limit=60
                )
            ],
            icon="summarization.svg"
        )
        
        code_latex = Agent(
            id="code_latex",
            name="Code & LaTeX Agent",
            description="Extracts and analyzes code and LaTeX formulas from papers",
            type="extract",
            capabilities=[
                AgentCapability(
                    name="extract_formulas",
                    description="Extracts LaTeX formulas from a paper",
                    parameters={"paper_id": "string"}
                ),
                AgentCapability(
                    name="analyze_code",
                    description="Analyzes code snippets from a paper",
                    parameters={"paper_id": "string"}
                )
            ],
            providers=[
                AgentProvider(
                    name="together",
                    model="codellama",
                    is_primary=True,
                    credits=25
                ),
                AgentProvider(
                    name="huggingface",
                    model="starcoder",
                    is_primary=False,
                    rate_limit=10
                )
            ],
            icon="code.svg"
        )
        
        embedding = Agent(
            id="embedding",
            name="Embedding Agent",
            description="Creates embeddings for documents and queries",
            type="embed",
            capabilities=[
                AgentCapability(
                    name="document_embedding",
                    description="Creates embeddings for documents",
                    parameters={"text": "string"}
                ),
                AgentCapability(
                    name="query_embedding",
                    description="Creates embeddings for queries",
                    parameters={"query": "string"}
                )
            ],
            providers=[
                AgentProvider(
                    name="cohere",
                    model="embed",
                    is_primary=True,
                    daily_limit=1000
                ),
                AgentProvider(
                    name="huggingface",
                    model="all-MiniLM-L6-v2",
                    is_primary=False,
                    rate_limit=10
                )
            ],
            icon="embedding.svg"
        )
        
        return [orchestrator, search, analysis, summarization, code_latex, embedding]
    except Exception as e:
        logger.error(f"Error listing agents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{agent_id}", response_model=Agent)
async def get_agent(agent_id: str):
    """Get an agent by ID"""
    try:
        # Retrieve agent from configuration
        logger.info(f"Retrieving agent with ID: {agent_id}")
        
        # Get all agents and find the one with the matching ID
        agents = await list_agents()
        for agent in agents:
            if agent.id == agent_id:
                return agent
        
        raise HTTPException(status_code=404, detail="Agent not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute", response_model=AgentResponse)
async def execute_agent(request: AgentRequest):
    """Execute an agent with the provided parameters"""
    try:
        # Execute the agent using the agent system
        logger.info(f"Executing agent with ID: {request.agent_id}, capability: {request.capability}")
        
        # Mock response for now
        return AgentResponse(
            agent_id=request.agent_id,
            capability=request.capability,
            result="This is a sample agent execution result.",
            provider_used="groq"
        )
    except Exception as e:
        logger.error(f"Error executing agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status", response_model=Dict[str, Any])
async def get_agent_status():
    """Get the status of all agent providers"""
    try:
        # Retrieve agent provider status
        logger.info("Retrieving agent provider status")
        
        # Mock response for now
        return {
            "groq": {
                "status": "available",
                "requests_today": 15,
                "limit": 30,
                "remaining": 15
            },
            "nvidia": {
                "status": "available",
                "requests_today": 50,
                "limit": 1000,
                "remaining": 950
            },
            "together": {
                "status": "available",
                "credits_used": 5,
                "credits_total": 25,
                "remaining": 20
            },
            "cohere": {
                "status": "available",
                "requests_today": 100,
                "limit": 1000,
                "remaining": 900
            },
            "google": {
                "status": "available",
                "requests_today": 20,
                "limit": 60,
                "remaining": 40
            },
            "huggingface": {
                "status": "available",
                "requests_today": 5,
                "limit": 10,
                "remaining": 5
            }
        }
    except Exception as e:
        logger.error(f"Error retrieving agent status: {e}")
        raise HTTPException(status_code=500, detail=str(e))