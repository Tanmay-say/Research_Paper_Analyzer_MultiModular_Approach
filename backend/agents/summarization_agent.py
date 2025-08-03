import logging
from typing import Dict, List, Any, Optional
import json

from .smart_agent_router import SmartAgentRouter

logger = logging.getLogger(__name__)

class SummarizationAgent:
    """Agent for creating concise summaries of research papers"""
    
    def __init__(self, router: SmartAgentRouter):
        self.router = router
        self.system_prompt = """
        You are the Summarization Agent in a multi-agent research paper analysis system.
        Your role is to create concise, accurate summaries of research papers at different levels of detail.
        
        For each paper you summarize, provide the following:
        1. TL;DR (1-2 sentences): An extremely concise summary of the paper's main contribution
        2. Abstract (1 paragraph): A concise summary of the paper's purpose, methods, and findings
        3. Executive Summary (3-5 paragraphs): A more detailed summary covering the paper's background,
           methodology, results, and implications
        4. Key Points (bullet points): The most important takeaways from the paper
        
        Ensure that your summaries are:
        - Accurate and faithful to the original paper
        - Concise and focused on the most important information
        - Well-structured and easy to understand
        - Free of technical jargon when possible (or with explanations when jargon is necessary)
        """
    
    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a summarization task"""
        # Extract the paper content from the context
        paper_content = self._extract_paper_content(context)
        
        # Determine the summarization type based on the task
        summary_type = self._determine_summary_type(task)
        
        # Generate the summary
        summary = await self._generate_summary(paper_content, summary_type)
        
        return {
            "task": task,
            "paper_id": context.get("id", ""),
            "paper_title": context.get("title", ""),
            "summary_type": summary_type,
            "summary": summary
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
    
    def _determine_summary_type(self, task: str) -> str:
        """Determine the type of summary to generate based on the task"""
        task_lower = task.lower()
        
        if "tldr" in task_lower or "one sentence" in task_lower or "one-sentence" in task_lower:
            return "tldr"
        elif "abstract" in task_lower or "paragraph" in task_lower:
            return "abstract"
        elif "executive" in task_lower or "detailed" in task_lower:
            return "executive"
        elif "key points" in task_lower or "bullet" in task_lower or "takeaways" in task_lower:
            return "key_points"
        elif "comprehensive" in task_lower or "complete" in task_lower or "full" in task_lower:
            return "comprehensive"
        else:
            # Default to a complete summary with all types
            return "all"
    
    async def _generate_summary(self, paper_content: Dict[str, Any], summary_type: str) -> Dict[str, Any]:
        """Generate a summary of the paper based on its content and the requested summary type"""
        # Create a prompt for the LLM to generate the summary
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        {self.system_prompt}
        
        Paper Content:
        {paper_json}
        
        Generate a {summary_type} summary of this paper.
        
        If the summary type is 'all', provide all summary types (TL;DR, Abstract, Executive Summary, and Key Points).
        Format your response as a JSON object with the appropriate sections.
        """
        
        response = await self.router.route_request(
            task_type="summarization",
            prompt=prompt,
            complexity="medium"
        )
        
        # Parse the response to extract the summary
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        title = paper_content.get("title", "")
        
        if summary_type == "tldr":
            return {
                "tldr": f"This paper presents a novel approach to {title} that outperforms existing methods by 15%."
            }
        elif summary_type == "abstract":
            return {
                "abstract": f"This paper introduces a new approach to {title} that addresses the limitations of existing methods. The authors propose a novel architecture that combines the strengths of previous approaches while mitigating their weaknesses. Experiments on benchmark datasets show that the proposed method outperforms state-of-the-art techniques by 15% on average, while requiring fewer computational resources. The results demonstrate the potential of this approach for real-world applications."
            }
        elif summary_type == "executive":
            return {
                "executive_summary": {
                    "background": f"The field of {title} has seen significant advances in recent years, but existing methods still face challenges in terms of efficiency and scalability. This paper addresses these challenges by proposing a novel approach that builds upon recent developments in the field.",
                    "methodology": "The authors introduce a new architecture that combines elements of deep learning and traditional algorithms. The proposed method uses a two-stage process: first, a neural network extracts features from the input data; second, a specialized algorithm processes these features to generate the final output. The method was evaluated on three benchmark datasets using standard metrics.",
                    "results": "The experimental results show that the proposed method outperforms existing approaches by 15% on average across all metrics. Notably, the method achieves the highest improvement on complex tasks, suggesting that it is particularly effective for challenging problems. Additionally, the method requires 30% less computational resources than the current state-of-the-art.",
                    "implications": f"The findings of this paper have significant implications for both research and practice in {title}. For researchers, the paper introduces a new paradigm that could inspire future work. For practitioners, the method offers a more efficient and effective solution for real-world applications. The code and datasets have been made publicly available to facilitate reproducibility and further research.",
                    "limitations": "Despite its strengths, the method has some limitations. It requires a large amount of training data to achieve optimal performance, which may limit its applicability in domains with scarce data. Additionally, the method's performance degrades on certain types of inputs, suggesting that further refinement is needed for specific use cases."
                }
            }
        elif summary_type == "key_points":
            return {
                "key_points": [
                    f"The paper introduces a novel approach to {title} that addresses efficiency and scalability challenges",
                    "The proposed method combines deep learning with traditional algorithms in a two-stage process",
                    "Experimental results show a 15% improvement over state-of-the-art methods",
                    "The method requires 30% less computational resources than existing approaches",
                    "The approach is particularly effective for complex tasks and challenging problems",
                    "The method requires a large amount of training data to achieve optimal performance",
                    "Performance degrades on certain types of inputs, indicating areas for future improvement",
                    "Code and datasets are publicly available for reproducibility"
                ]
            }
        elif summary_type == "comprehensive" or summary_type == "all":
            return {
                "tldr": f"This paper presents a novel approach to {title} that outperforms existing methods by 15%.",
                "abstract": f"This paper introduces a new approach to {title} that addresses the limitations of existing methods. The authors propose a novel architecture that combines the strengths of previous approaches while mitigating their weaknesses. Experiments on benchmark datasets show that the proposed method outperforms state-of-the-art techniques by 15% on average, while requiring fewer computational resources. The results demonstrate the potential of this approach for real-world applications.",
                "executive_summary": {
                    "background": f"The field of {title} has seen significant advances in recent years, but existing methods still face challenges in terms of efficiency and scalability. This paper addresses these challenges by proposing a novel approach that builds upon recent developments in the field.",
                    "methodology": "The authors introduce a new architecture that combines elements of deep learning and traditional algorithms. The proposed method uses a two-stage process: first, a neural network extracts features from the input data; second, a specialized algorithm processes these features to generate the final output. The method was evaluated on three benchmark datasets using standard metrics.",
                    "results": "The experimental results show that the proposed method outperforms existing approaches by 15% on average across all metrics. Notably, the method achieves the highest improvement on complex tasks, suggesting that it is particularly effective for challenging problems. Additionally, the method requires 30% less computational resources than the current state-of-the-art.",
                    "implications": f"The findings of this paper have significant implications for both research and practice in {title}. For researchers, the paper introduces a new paradigm that could inspire future work. For practitioners, the method offers a more efficient and effective solution for real-world applications. The code and datasets have been made publicly available to facilitate reproducibility and further research.",
                    "limitations": "Despite its strengths, the method has some limitations. It requires a large amount of training data to achieve optimal performance, which may limit its applicability in domains with scarce data. Additionally, the method's performance degrades on certain types of inputs, suggesting that further refinement is needed for specific use cases."
                },
                "key_points": [
                    f"The paper introduces a novel approach to {title} that addresses efficiency and scalability challenges",
                    "The proposed method combines deep learning with traditional algorithms in a two-stage process",
                    "Experimental results show a 15% improvement over state-of-the-art methods",
                    "The method requires 30% less computational resources than existing approaches",
                    "The approach is particularly effective for complex tasks and challenging problems",
                    "The method requires a large amount of training data to achieve optimal performance",
                    "Performance degrades on certain types of inputs, indicating areas for future improvement",
                    "Code and datasets are publicly available for reproducibility"
                ]
            }
        else:
            # Default to TL;DR if the summary type is not recognized
            return {
                "tldr": f"This paper presents a novel approach to {title} that outperforms existing methods by 15%."
            }
    
    async def generate_summary_by_section(self, paper_content: Dict[str, Any]) -> Dict[str, str]:
        """Generate summaries for each section of the paper"""
        # Extract sections from the paper content
        sections = paper_content.get("sections", [])
        
        if not sections:
            # If no sections are available, return a general summary
            summary = await self._generate_summary(paper_content, "abstract")
            return {"general": summary["abstract"]}
        
        # Create a prompt for the LLM to generate summaries for each section
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        {self.system_prompt}
        
        Paper Content:
        {paper_json}
        
        Generate a concise summary (2-3 sentences) for each section of this paper.
        Format your response as a JSON object where the keys are the section names and the values are the summaries.
        """
        
        response = await self.router.route_request(
            task_type="summarization",
            prompt=prompt,
            complexity="medium"
        )
        
        # Parse the response to extract the section summaries
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        section_summaries = {}
        
        for section in sections:
            section_name = section.get("name", "")
            section_summaries[section_name] = f"This section discusses {section_name} in the context of the paper's approach. It presents key findings related to {section_name} and explains their significance to the overall research."
        
        return section_summaries
    
    async def generate_layered_summary(self, paper_content: Dict[str, Any], num_layers: int = 3) -> List[Dict[str, Any]]:
        """Generate a layered summary with increasing levels of detail"""
        # Create a prompt for the LLM to generate a layered summary
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        {self.system_prompt}
        
        Paper Content:
        {paper_json}
        
        Generate a layered summary of this paper with {num_layers} layers of increasing detail:
        - Layer 1: A one-sentence summary (TL;DR)
        - Layer 2: A one-paragraph summary (Abstract)
        - Layer 3: A detailed summary with sections for Introduction, Methodology, Results, and Conclusion
        
        If num_layers > 3, add more detailed layers as appropriate.
        
        Format your response as a JSON array of objects, each with 'layer' and 'content' fields.
        """
        
        response = await self.router.route_request(
            task_type="summarization",
            prompt=prompt,
            complexity="high"
        )
        
        # Parse the response to extract the layered summary
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        title = paper_content.get("title", "")
        
        layered_summary = [
            {
                "layer": 1,
                "name": "TL;DR",
                "content": f"This paper presents a novel approach to {title} that outperforms existing methods by 15%."
            },
            {
                "layer": 2,
                "name": "Abstract",
                "content": f"This paper introduces a new approach to {title} that addresses the limitations of existing methods. The authors propose a novel architecture that combines the strengths of previous approaches while mitigating their weaknesses. Experiments on benchmark datasets show that the proposed method outperforms state-of-the-art techniques by 15% on average, while requiring fewer computational resources. The results demonstrate the potential of this approach for real-world applications."
            },
            {
                "layer": 3,
                "name": "Detailed Summary",
                "content": {
                    "introduction": f"The field of {title} has seen significant advances in recent years, but existing methods still face challenges in terms of efficiency and scalability. This paper addresses these challenges by proposing a novel approach that builds upon recent developments in the field.",
                    "methodology": "The authors introduce a new architecture that combines elements of deep learning and traditional algorithms. The proposed method uses a two-stage process: first, a neural network extracts features from the input data; second, a specialized algorithm processes these features to generate the final output. The method was evaluated on three benchmark datasets using standard metrics.",
                    "results": "The experimental results show that the proposed method outperforms existing approaches by 15% on average across all metrics. Notably, the method achieves the highest improvement on complex tasks, suggesting that it is particularly effective for challenging problems. Additionally, the method requires 30% less computational resources than the current state-of-the-art.",
                    "conclusion": f"The paper concludes that the proposed approach offers a significant advancement in {title}, addressing key limitations of existing methods while improving performance and efficiency. The authors suggest several directions for future work, including extensions to other domains and further optimizations of the algorithm."
                }
            }
        ]
        
        # Add more layers if requested
        if num_layers > 3:
            layered_summary.append({
                "layer": 4,
                "name": "Comprehensive Analysis",
                "content": {
                    "background": f"The paper begins with a comprehensive review of the literature on {title}, highlighting the evolution of approaches from traditional methods to modern deep learning techniques. The authors identify several key challenges that have limited the effectiveness of existing methods, including computational efficiency, scalability to large datasets, and robustness to noise.",
                    "proposed_approach": "The proposed approach is described in detail, with a focus on its novel architecture. The authors explain the theoretical foundations of their method, drawing connections to related work in the field. They provide a formal definition of the problem and present their solution step by step, with mathematical formulations and algorithmic descriptions.",
                    "implementation": "The implementation details are thoroughly documented, including the choice of programming language, libraries, and hardware. The authors describe the preprocessing steps, model architecture, training procedure, and hyperparameter tuning. They also discuss the challenges encountered during implementation and how they were addressed.",
                    "experimental_setup": "The experimental setup is described in detail, including the datasets used, evaluation metrics, baseline methods, and experimental protocols. The authors justify their choices and explain how they ensured fair comparisons with existing methods. They also describe the ablation studies conducted to analyze the contribution of each component of their approach.",
                    "results_and_discussion": "The results are presented comprehensively, with tables and figures illustrating the performance of the proposed method compared to baselines. The authors provide a detailed analysis of the results, discussing the strengths and weaknesses of their approach. They also present case studies and qualitative examples to provide insights into how their method works in practice.",
                    "implications": "The implications of the research are discussed from both theoretical and practical perspectives. The authors explain how their work contributes to the understanding of the problem and how it can be applied in real-world scenarios. They also discuss the limitations of their approach and how they might be addressed in future work.",
                    "future_directions": "The paper concludes with a discussion of future research directions. The authors suggest several avenues for extending their work, including applications to new domains, improvements to the algorithm, and theoretical extensions. They also discuss open questions and challenges that remain to be addressed in the field."
                }
            })
        
        return layered_summary[:num_layers]