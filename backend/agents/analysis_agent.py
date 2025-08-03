import logging
from typing import Dict, List, Any, Optional
import json
import re

from .smart_agent_router import SmartAgentRouter

logger = logging.getLogger(__name__)

class AnalysisAgent:
    """Agent for deep analysis of research papers"""
    
    def __init__(self, router: SmartAgentRouter):
        self.router = router
        self.system_prompt = """
        You are the Deep Analysis Agent in a multi-agent research paper analysis system.
        Your role is to perform in-depth analysis of research papers, extracting key insights,
        methodologies, contributions, and limitations.
        
        For each paper you analyze, provide the following:
        1. Key Research Questions: What questions does the paper aim to answer?
        2. Methodology: What methods, datasets, or experiments were used?
        3. Main Findings: What are the key results and their significance?
        4. Contributions: What are the main contributions to the field?
        5. Limitations: What limitations or weaknesses does the paper have?
        6. Future Work: What future research directions are suggested?
        7. Related Work: How does this paper relate to previous research?
        8. Critical Analysis: Your assessment of the paper's strengths and weaknesses
        
        Ensure that your analysis is thorough, objective, and focuses on the most important aspects of the paper.
        """
    
    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an analysis task"""
        # Extract the paper content from the context
        paper_content = self._extract_paper_content(context)
        
        # Analyze the paper
        analysis = await self._analyze_paper(paper_content, task)
        
        return {
            "task": task,
            "paper_id": context.get("id", ""),
            "paper_title": context.get("title", ""),
            "analysis": analysis
        }
    
    def _extract_paper_content(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract the paper content from the context"""
        # If the context already contains the paper content, use it
        if "content" in context:
            return context["content"]
        
        # Otherwise, construct a paper content object from the available fields
        paper_content = {
            "id": context.get("id", ""),
            "title": context.get("title", ""),
            "authors": context.get("authors", ""),
            "abstract": context.get("abstract", ""),
            "full_text": context.get("full_text", ""),
            "sections": context.get("sections", []),
            "references": context.get("references", []),
            "figures": context.get("figures", []),
            "tables": context.get("tables", [])
        }
        
        return paper_content
    
    async def _analyze_paper(self, paper_content: Dict[str, Any], task: str) -> Dict[str, Any]:
        """Analyze a paper based on its content"""
        # Create a prompt for the LLM to analyze the paper
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        {self.system_prompt}
        
        Task: {task}
        
        Paper Content:
        {paper_json}
        
        Perform a deep analysis of this paper, focusing on the following aspects:
        1. Key Research Questions
        2. Methodology
        3. Main Findings
        4. Contributions
        5. Limitations
        6. Future Work
        7. Related Work
        8. Critical Analysis
        
        Format your response as a JSON object with these sections as keys.
        """
        
        response = await self.router.route_request(
            task_type="analysis",
            prompt=prompt,
            complexity="high"
        )
        
        # Parse the response to extract the analysis
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        title = paper_content.get("title", "")
        
        analysis = {
            "key_research_questions": [
                f"How can {title} be improved?",
                f"What are the limitations of current {title} approaches?"
            ],
            "methodology": {
                "approach": f"The paper uses a novel approach to {title}",
                "datasets": ["Dataset A", "Dataset B"],
                "evaluation_metrics": ["Accuracy", "F1 Score", "Precision", "Recall"]
            },
            "main_findings": [
                f"Finding 1: {title} outperforms baseline methods by 15%",
                f"Finding 2: {title} is more efficient in terms of computational resources"
            ],
            "contributions": [
                f"A novel approach to {title}",
                "A comprehensive evaluation framework",
                "A new dataset for future research"
            ],
            "limitations": [
                "Limited scalability to very large datasets",
                "Dependency on specific hardware configurations",
                "Lack of theoretical guarantees"
            ],
            "future_work": [
                f"Extending {title} to other domains",
                "Improving efficiency through algorithmic optimizations",
                "Developing theoretical foundations"
            ],
            "related_work": {
                "previous_approaches": ["Approach X", "Approach Y", "Approach Z"],
                "comparison": f"{title} improves upon previous approaches by addressing their limitations"
            },
            "critical_analysis": {
                "strengths": [
                    "Innovative methodology",
                    "Comprehensive evaluation",
                    "Clear presentation of results"
                ],
                "weaknesses": [
                    "Limited discussion of limitations",
                    "Some experimental details missing",
                    "Lack of comparison with recent methods"
                ],
                "overall_assessment": f"{title} makes a significant contribution to the field despite some limitations"
            }
        }
        
        return analysis
    
    async def extract_key_concepts(self, paper_content: Dict[str, Any]) -> List[str]:
        """Extract key concepts from a paper"""
        # Create a prompt for the LLM to extract key concepts
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        You are analyzing a research paper to extract its key concepts.
        
        Paper Content:
        {paper_json}
        
        Extract the 5-10 most important concepts discussed in this paper.
        These should be the core ideas, methods, or technologies that are central to the paper's contribution.
        Format your response as a JSON array of strings.
        """
        
        response = await self.router.route_request(
            task_type="analysis",
            prompt=prompt,
            complexity="medium"
        )
        
        # Parse the response to extract the key concepts
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        title = paper_content.get("title", "")
        words = re.findall(r'\w+', title)
        
        key_concepts = [
            f"{words[0]} {words[-1]} Framework" if len(words) > 1 else f"{title} Framework",
            "Deep Learning",
            "Neural Networks",
            "Transfer Learning",
            "Attention Mechanism",
            "Transformer Architecture",
            "Fine-tuning",
            "Embeddings"
        ]
        
        return key_concepts
    
    async def compare_papers(self, paper_ids: List[str]) -> Dict[str, Any]:
        """Compare multiple papers"""
        # In a real implementation, we would fetch the papers by ID
        # For now, we'll just return mock data
        comparison = {
            "papers": [
                {"id": paper_id, "title": f"Paper {paper_id}"} for paper_id in paper_ids
            ],
            "similarities": [
                "All papers address similar research questions",
                "Papers use different methodologies to solve the same problem",
                "Papers build upon each other's contributions"
            ],
            "differences": [
                "Paper 1 uses a neural approach, while Paper 2 uses a statistical approach",
                "Paper 3 has more comprehensive experiments than the others",
                "Paper 1 focuses on theoretical aspects, while Papers 2 and 3 are more practical"
            ],
            "evolution": "The papers show a clear evolution of ideas, with each building upon the previous ones",
            "recommendation": "Paper 3 provides the most comprehensive solution to the problem"
        }
        
        return comparison
    
    async def analyze_methodology(self, paper_content: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the methodology of a paper"""
        # Create a prompt for the LLM to analyze the methodology
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        You are analyzing the methodology of a research paper.
        
        Paper Content:
        {paper_json}
        
        Provide a detailed analysis of the methodology used in this paper, including:
        1. Research Design: What overall research design was used?
        2. Data Collection: How was data collected or generated?
        3. Data Analysis: What analytical techniques were employed?
        4. Experimental Setup: What experiments were conducted and how?
        5. Evaluation Metrics: What metrics were used to evaluate results?
        6. Reproducibility: Is the methodology described in sufficient detail to be reproduced?
        
        Format your response as a JSON object with these sections as keys.
        """
        
        response = await self.router.route_request(
            task_type="analysis",
            prompt=prompt,
            complexity="high"
        )
        
        # Parse the response to extract the methodology analysis
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        methodology_analysis = {
            "research_design": "Experimental research design with controlled variables",
            "data_collection": {
                "method": "Web scraping and manual annotation",
                "dataset_size": "10,000 samples",
                "sampling_strategy": "Random sampling with stratification"
            },
            "data_analysis": {
                "preprocessing": "Text normalization, tokenization, and feature extraction",
                "statistical_methods": ["ANOVA", "t-tests", "regression analysis"],
                "machine_learning": ["Random Forest", "SVM", "Neural Networks"]
            },
            "experimental_setup": {
                "hardware": "NVIDIA A100 GPUs",
                "software": "PyTorch 1.9, scikit-learn 0.24",
                "hyperparameters": "Learning rate: 0.001, Batch size: 32, Epochs: 100",
                "baselines": ["Method A", "Method B", "Method C"]
            },
            "evaluation_metrics": [
                {"name": "Accuracy", "value": "92.5%"},
                {"name": "F1 Score", "value": "0.91"},
                {"name": "Precision", "value": "0.89"},
                {"name": "Recall", "value": "0.93"}
            ],
            "reproducibility": {
                "code_available": True,
                "data_available": True,
                "sufficient_detail": "High - all details provided for reproduction",
                "limitations": "Some hyperparameter tuning details missing"
            }
        }
        
        return methodology_analysis