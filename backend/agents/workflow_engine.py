import logging
import asyncio
from typing import Dict, List, Any, Optional, Callable
import json
import uuid
from datetime import datetime

from langchain.graphs import NetworkxEntityGraph
import networkx as nx

from .orchestrator_agent import OrchestratorAgent
from .research_agent import ResearchAgent
from .analysis_agent import AnalysisAgent
from .summarization_agent import SummarizationAgent
from .code_agent import CodeAgent
from .embedding_agent import EmbeddingAgent
from .smart_agent_router import SmartAgentRouter

logger = logging.getLogger(__name__)

class WorkflowEngine:
    """Engine for managing and executing agent workflows"""
    
    def __init__(self, router: SmartAgentRouter):
        self.router = router
        self.orchestrator = OrchestratorAgent(router)
        self.research_agent = ResearchAgent(router)
        self.analysis_agent = AnalysisAgent(router)
        self.summarization_agent = SummarizationAgent(router)
        self.code_agent = CodeAgent(router)
        self.embedding_agent = EmbeddingAgent(router)
        
        # Store active workflows
        self.active_workflows: Dict[str, Dict[str, Any]] = {}
        
        # Store workflow templates
        self.workflow_templates = self._initialize_workflow_templates()
    
    def _initialize_workflow_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize predefined workflow templates"""
        templates = {
            "paper_search_and_summary": {
                "name": "Paper Search and Summary",
                "description": "Search for papers on a topic and generate summaries",
                "nodes": [
                    {"id": "1", "type": "research", "position": {"x": 100, "y": 100}, "data": {"label": "Research"}},
                    {"id": "2", "type": "summarization", "position": {"x": 300, "y": 100}, "data": {"label": "Summarization"}}
                ],
                "edges": [
                    {"id": "e1-2", "source": "1", "target": "2"}
                ]
            },
            "deep_paper_analysis": {
                "name": "Deep Paper Analysis",
                "description": "Analyze a paper in depth, including code and formulas",
                "nodes": [
                    {"id": "1", "type": "analysis", "position": {"x": 100, "y": 100}, "data": {"label": "Analysis"}},
                    {"id": "2", "type": "code", "position": {"x": 300, "y": 50}, "data": {"label": "Code & LaTeX"}},
                    {"id": "3", "type": "summarization", "position": {"x": 300, "y": 150}, "data": {"label": "Summarization"}}
                ],
                "edges": [
                    {"id": "e1-2", "source": "1", "target": "2"},
                    {"id": "e1-3", "source": "1", "target": "3"}
                ]
            },
            "literature_review": {
                "name": "Literature Review",
                "description": "Comprehensive review of multiple papers on a topic",
                "nodes": [
                    {"id": "1", "type": "research", "position": {"x": 100, "y": 100}, "data": {"label": "Research"}},
                    {"id": "2", "type": "analysis", "position": {"x": 300, "y": 100}, "data": {"label": "Analysis"}},
                    {"id": "3", "type": "embedding", "position": {"x": 500, "y": 50}, "data": {"label": "Embedding"}},
                    {"id": "4", "type": "summarization", "position": {"x": 500, "y": 150}, "data": {"label": "Summarization"}}
                ],
                "edges": [
                    {"id": "e1-2", "source": "1", "target": "2"},
                    {"id": "e2-3", "source": "2", "target": "3"},
                    {"id": "e2-4", "source": "2", "target": "4"}
                ]
            },
            "code_implementation": {
                "name": "Code Implementation",
                "description": "Extract and implement code from research papers",
                "nodes": [
                    {"id": "1", "type": "research", "position": {"x": 100, "y": 100}, "data": {"label": "Research"}},
                    {"id": "2", "type": "analysis", "position": {"x": 300, "y": 100}, "data": {"label": "Analysis"}},
                    {"id": "3", "type": "code", "position": {"x": 500, "y": 100}, "data": {"label": "Code & LaTeX"}}
                ],
                "edges": [
                    {"id": "e1-2", "source": "1", "target": "2"},
                    {"id": "e2-3", "source": "2", "target": "3"}
                ]
            },
            "semantic_search": {
                "name": "Semantic Search",
                "description": "Create embeddings and perform semantic search across papers",
                "nodes": [
                    {"id": "1", "type": "research", "position": {"x": 100, "y": 100}, "data": {"label": "Research"}},
                    {"id": "2", "type": "embedding", "position": {"x": 300, "y": 100}, "data": {"label": "Embedding"}},
                    {"id": "3", "type": "analysis", "position": {"x": 500, "y": 100}, "data": {"label": "Analysis"}}
                ],
                "edges": [
                    {"id": "e1-2", "source": "1", "target": "2"},
                    {"id": "e2-3", "source": "2", "target": "3"}
                ]
            }
        }
        
        return templates
    
    def get_workflow_templates(self) -> List[Dict[str, Any]]:
        """Get all available workflow templates"""
        return [{
            "id": template_id,
            "name": template["name"],
            "description": template["description"],
            "nodes": template["nodes"],
            "edges": template["edges"]
        } for template_id, template in self.workflow_templates.items()]
    
    def get_workflow_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific workflow template by ID"""
        if template_id in self.workflow_templates:
            template = self.workflow_templates[template_id]
            return {
                "id": template_id,
                "name": template["name"],
                "description": template["description"],
                "nodes": template["nodes"],
                "edges": template["edges"]
            }
        return None
    
    async def create_workflow(self, workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new workflow"""
        workflow_id = str(uuid.uuid4())
        
        # Create the workflow object
        workflow = {
            "id": workflow_id,
            "name": workflow_data.get("name", "Untitled Workflow"),
            "description": workflow_data.get("description", ""),
            "nodes": workflow_data.get("nodes", []),
            "edges": workflow_data.get("edges", []),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "status": "created",
            "results": {}
        }
        
        # Store the workflow
        self.active_workflows[workflow_id] = workflow
        
        return workflow
    
    def get_workflow(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get a workflow by ID"""
        return self.active_workflows.get(workflow_id)
    
    def update_workflow(self, workflow_id: str, workflow_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update an existing workflow"""
        if workflow_id not in self.active_workflows:
            return None
        
        # Get the existing workflow
        workflow = self.active_workflows[workflow_id]
        
        # Update the workflow fields
        if "name" in workflow_data:
            workflow["name"] = workflow_data["name"]
        if "description" in workflow_data:
            workflow["description"] = workflow_data["description"]
        if "nodes" in workflow_data:
            workflow["nodes"] = workflow_data["nodes"]
        if "edges" in workflow_data:
            workflow["edges"] = workflow_data["edges"]
        
        # Update the updated_at timestamp
        workflow["updated_at"] = datetime.now().isoformat()
        
        return workflow
    
    def delete_workflow(self, workflow_id: str) -> bool:
        """Delete a workflow by ID"""
        if workflow_id in self.active_workflows:
            del self.active_workflows[workflow_id]
            return True
        return False
    
    async def execute_workflow(self, workflow_id: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a workflow by ID"""
        workflow = self.get_workflow(workflow_id)
        
        if not workflow:
            raise ValueError(f"Workflow with ID {workflow_id} not found")
        
        # Update workflow status
        workflow["status"] = "running"
        workflow["started_at"] = datetime.now().isoformat()
        
        try:
            # Build a graph from the workflow nodes and edges
            graph = self._build_graph(workflow)
            
            # Execute the workflow
            results = await self._execute_graph(graph, parameters)
            
            # Update workflow with results
            workflow["results"] = results
            workflow["status"] = "completed"
            workflow["completed_at"] = datetime.now().isoformat()
            
            return {
                "workflow_id": workflow_id,
                "status": "completed",
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error executing workflow {workflow_id}: {str(e)}")
            
            # Update workflow status
            workflow["status"] = "failed"
            workflow["error"] = str(e)
            workflow["completed_at"] = datetime.now().isoformat()
            
            return {
                "workflow_id": workflow_id,
                "status": "failed",
                "error": str(e)
            }
    
    def _build_graph(self, workflow: Dict[str, Any]) -> nx.DiGraph:
        """Build a directed graph from workflow nodes and edges"""
        graph = nx.DiGraph()
        
        # Add nodes
        for node in workflow["nodes"]:
            node_id = node["id"]
            node_type = node["type"]
            node_data = node.get("data", {})
            
            graph.add_node(node_id, type=node_type, data=node_data)
        
        # Add edges
        for edge in workflow["edges"]:
            source = edge["source"]
            target = edge["target"]
            
            graph.add_edge(source, target)
        
        return graph
    
    async def _execute_graph(self, graph: nx.DiGraph, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a workflow graph"""
        # Find the root nodes (nodes with no incoming edges)
        root_nodes = [node for node, in_degree in graph.in_degree() if in_degree == 0]
        
        if not root_nodes:
            raise ValueError("Workflow graph has no root nodes")
        
        # Initialize results dictionary
        results = {}
        
        # Execute the graph starting from the root nodes
        for root_node in root_nodes:
            await self._execute_node(graph, root_node, parameters, results)
        
        return results
    
    async def _execute_node(self, graph: nx.DiGraph, node_id: str, parameters: Dict[str, Any], results: Dict[str, Any]) -> None:
        """Execute a single node in the workflow graph"""
        # Get the node data
        node_type = graph.nodes[node_id]["type"]
        node_data = graph.nodes[node_id]["data"]
        
        # Create the context for the node execution
        context = {
            "parameters": parameters,
            "results": results,
            "node_data": node_data
        }
        
        # Execute the node based on its type
        node_result = await self._execute_agent(node_type, context)
        
        # Store the result
        results[node_id] = node_result
        
        # Execute the child nodes
        for child_node in graph.successors(node_id):
            # Check if all parent nodes of the child have been executed
            parent_nodes = list(graph.predecessors(child_node))
            all_parents_executed = all(parent in results for parent in parent_nodes)
            
            if all_parents_executed:
                await self._execute_node(graph, child_node, parameters, results)
    
    async def _execute_agent(self, agent_type: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an agent based on its type"""
        parameters = context["parameters"]
        task = parameters.get("task", "")
        
        if agent_type == "research":
            return await self.research_agent.execute(task, context)
        elif agent_type == "analysis":
            return await self.analysis_agent.execute(task, context)
        elif agent_type == "summarization":
            return await self.summarization_agent.execute(task, context)
        elif agent_type == "code":
            return await self.code_agent.execute(task, context)
        elif agent_type == "embedding":
            return await self.embedding_agent.execute(task, context)
        elif agent_type == "orchestrator":
            return await self.orchestrator.execute(task, context)
        else:
            raise ValueError(f"Unknown agent type: {agent_type}")
    
    async def execute_agent_directly(self, agent_type: str, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an agent directly without a workflow"""
        return await self._execute_agent(agent_type, {"parameters": {"task": task}, "results": {}, "node_data": {}, **context})