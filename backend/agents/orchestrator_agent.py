import logging
from typing import Dict, List, Any, Optional
import json
from langchain.prompts import PromptTemplate
from langgraph.graph import StateGraph, END

from .smart_agent_router import SmartAgentRouter

logger = logging.getLogger(__name__)

class OrchestratorAgent:
    """Orchestrator Agent that coordinates the workflow between specialized agents"""
    
    def __init__(self, router: SmartAgentRouter):
        self.router = router
        self.system_prompt = """
        You are the Orchestrator Agent in a multi-agent research paper analysis system.
        Your role is to coordinate the workflow between specialized agents to analyze research papers effectively.
        
        Based on the user's request, you will:
        1. Determine which specialized agents to invoke and in what order
        2. Break down complex tasks into simpler subtasks
        3. Aggregate and synthesize results from different agents
        4. Ensure the final output meets the user's requirements
        
        Available specialized agents:
        - Research & Search Agent: Finds relevant papers and information
        - Deep Analysis Agent: Performs in-depth analysis of paper content
        - Summarization Agent: Creates concise summaries of papers
        - Code & LaTeX Agent: Extracts and explains code or mathematical formulas
        - Embedding Agent: Creates vector embeddings for semantic search
        
        You must determine the most efficient workflow based on the user's request.
        """
    
    async def create_workflow(self, user_request: str) -> Dict[str, Any]:
        """Create a workflow based on the user's request"""
        prompt = f"{self.system_prompt}\n\nUser Request: {user_request}\n\nCreate a workflow to address this request. For each step, specify which agent to use and what task they should perform."
        
        response = await self.router.route_request(
            task_type="orchestration",
            prompt=prompt,
            complexity="medium"
        )
        
        # Parse the response to extract the workflow
        # This is a simplified version - in a real implementation, we would parse the LLM response
        # to extract a structured workflow
        try:
            # For now, we'll just return a mock workflow
            workflow = {
                "name": "Generated Workflow",
                "description": "Workflow generated based on user request",
                "steps": [
                    {"agent": "research", "task": "Find relevant papers"},
                    {"agent": "analysis", "task": "Analyze paper content"},
                    {"agent": "summarization", "task": "Create summary"},
                ]
            }
            
            return {
                "workflow": workflow,
                "provider_info": {
                    "provider": response["provider"],
                    "model": response["model"]
                }
            }
        except Exception as e:
            logger.error(f"Error creating workflow: {e}")
            raise
    
    async def execute_workflow(self, workflow: Dict[str, Any], paper_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a workflow on a paper"""
        results = {}
        
        for step in workflow["steps"]:
            agent_type = step["agent"]
            task = step["task"]
            
            # Execute the step using the appropriate agent
            if agent_type == "research":
                from .research_agent import ResearchAgent
                agent = ResearchAgent(self.router)
                step_result = await agent.execute(task, paper_data)
            elif agent_type == "analysis":
                from .analysis_agent import AnalysisAgent
                agent = AnalysisAgent(self.router)
                step_result = await agent.execute(task, paper_data)
            elif agent_type == "summarization":
                from .summarization_agent import SummarizationAgent
                agent = SummarizationAgent(self.router)
                step_result = await agent.execute(task, paper_data)
            elif agent_type == "code":
                from .code_agent import CodeAgent
                agent = CodeAgent(self.router)
                step_result = await agent.execute(task, paper_data)
            elif agent_type == "embedding":
                from .embedding_agent import EmbeddingAgent
                agent = EmbeddingAgent(self.router)
                step_result = await agent.execute(task, paper_data)
            else:
                raise ValueError(f"Unknown agent type: {agent_type}")
            
            # Store the result
            results[agent_type] = step_result
        
        # Synthesize the results
        synthesis = await self._synthesize_results(results, paper_data)
        
        return {
            "workflow_name": workflow["name"],
            "paper_id": paper_data.get("id", ""),
            "paper_title": paper_data.get("title", ""),
            "results": results,
            "synthesis": synthesis
        }
    
    async def _synthesize_results(self, results: Dict[str, Any], paper_data: Dict[str, Any]) -> str:
        """Synthesize results from different agents"""
        # Create a prompt for synthesis
        results_str = json.dumps(results, indent=2)
        paper_info = f"Title: {paper_data.get('title', '')}\nAuthors: {paper_data.get('authors', '')}\nAbstract: {paper_data.get('abstract', '')}"
        
        prompt = f"""
        You are synthesizing results from multiple specialized agents that have analyzed a research paper.
        
        Paper Information:
        {paper_info}
        
        Agent Results:
        {results_str}
        
        Please create a comprehensive synthesis of these results, highlighting the key findings,
        methodologies, contributions, and limitations of the paper. Ensure that your synthesis
        is coherent, well-structured, and captures the most important aspects of the paper.
        """
        
        response = await self.router.route_request(
            task_type="orchestration",
            prompt=prompt,
            complexity="high"
        )
        
        return response["result"]

    def build_langgraph(self) -> StateGraph:
        """Build a LangGraph for the orchestration workflow"""
        # Define the state schema
        class AgentState:
            paper_data: Dict[str, Any]
            user_request: str
            current_agent: str
            results: Dict[str, Any]
            next_steps: List[Dict[str, Any]]
            final_output: Optional[str] = None
        
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Define nodes for each agent
        async def determine_workflow(state):
            """Determine the workflow based on user request"""
            workflow = await self.create_workflow(state["user_request"])
            return {"next_steps": workflow["workflow"]["steps"], "current_agent": "orchestrator", "results": {}}
        
        async def research_agent(state):
            """Execute the research agent"""
            from .research_agent import ResearchAgent
            agent = ResearchAgent(self.router)
            
            # Find the task for this agent
            task = next((step["task"] for step in state["next_steps"] if step["agent"] == "research"), "")
            if not task:
                return {"current_agent": "next"}
            
            result = await agent.execute(task, state["paper_data"])
            
            # Update the results
            new_results = state["results"].copy()
            new_results["research"] = result
            
            return {"results": new_results, "current_agent": "next"}
        
        async def analysis_agent(state):
            """Execute the analysis agent"""
            from .analysis_agent import AnalysisAgent
            agent = AnalysisAgent(self.router)
            
            # Find the task for this agent
            task = next((step["task"] for step in state["next_steps"] if step["agent"] == "analysis"), "")
            if not task:
                return {"current_agent": "next"}
            
            result = await agent.execute(task, state["paper_data"])
            
            # Update the results
            new_results = state["results"].copy()
            new_results["analysis"] = result
            
            return {"results": new_results, "current_agent": "next"}
        
        async def summarization_agent(state):
            """Execute the summarization agent"""
            from .summarization_agent import SummarizationAgent
            agent = SummarizationAgent(self.router)
            
            # Find the task for this agent
            task = next((step["task"] for step in state["next_steps"] if step["agent"] == "summarization"), "")
            if not task:
                return {"current_agent": "next"}
            
            result = await agent.execute(task, state["paper_data"])
            
            # Update the results
            new_results = state["results"].copy()
            new_results["summarization"] = result
            
            return {"results": new_results, "current_agent": "next"}
        
        async def code_agent(state):
            """Execute the code agent"""
            from .code_agent import CodeAgent
            agent = CodeAgent(self.router)
            
            # Find the task for this agent
            task = next((step["task"] for step in state["next_steps"] if step["agent"] == "code"), "")
            if not task:
                return {"current_agent": "next"}
            
            result = await agent.execute(task, state["paper_data"])
            
            # Update the results
            new_results = state["results"].copy()
            new_results["code"] = result
            
            return {"results": new_results, "current_agent": "next"}
        
        async def embedding_agent(state):
            """Execute the embedding agent"""
            from .embedding_agent import EmbeddingAgent
            agent = EmbeddingAgent(self.router)
            
            # Find the task for this agent
            task = next((step["task"] for step in state["next_steps"] if step["agent"] == "embedding"), "")
            if not task:
                return {"current_agent": "next"}
            
            result = await agent.execute(task, state["paper_data"])
            
            # Update the results
            new_results = state["results"].copy()
            new_results["embedding"] = result
            
            return {"results": new_results, "current_agent": "next"}
        
        async def synthesize_results(state):
            """Synthesize results from all agents"""
            synthesis = await self._synthesize_results(state["results"], state["paper_data"])
            return {"final_output": synthesis, "current_agent": "done"}
        
        # Add nodes to the graph
        workflow.add_node("determine_workflow", determine_workflow)
        workflow.add_node("research_agent", research_agent)
        workflow.add_node("analysis_agent", analysis_agent)
        workflow.add_node("summarization_agent", summarization_agent)
        workflow.add_node("code_agent", code_agent)
        workflow.add_node("embedding_agent", embedding_agent)
        workflow.add_node("synthesize_results", synthesize_results)
        
        # Define edges
        workflow.add_edge("determine_workflow", "research_agent")
        workflow.add_edge("research_agent", "analysis_agent")
        workflow.add_edge("analysis_agent", "summarization_agent")
        workflow.add_edge("summarization_agent", "code_agent")
        workflow.add_edge("code_agent", "embedding_agent")
        workflow.add_edge("embedding_agent", "synthesize_results")
        workflow.add_edge("synthesize_results", END)
        
        # Set the entry point
        workflow.set_entry_point("determine_workflow")
        
        return workflow