import logging
from typing import Dict, List, Any, Optional
import json
import re
import requests
from datetime import datetime

from .smart_agent_router import SmartAgentRouter

logger = logging.getLogger(__name__)

class ResearchAgent:
    """Agent for research and search operations"""
    
    def __init__(self, router: SmartAgentRouter):
        self.router = router
        self.system_prompt = """
        You are the Research & Search Agent in a multi-agent research paper analysis system.
        Your role is to find relevant papers and information based on user queries.
        
        You can search for papers from the following sources:
        - ArXiv: For preprints in physics, mathematics, computer science, etc.
        - PubMed Central: For biomedical and life sciences research
        - Semantic Scholar: For a wide range of academic papers
        
        For each paper you find, extract and provide the following information:
        - Title
        - Authors
        - Publication date
        - Abstract
        - DOI or URL
        - Keywords or categories
        
        Ensure that your search results are relevant to the user's query and provide a brief
        explanation of why each paper is relevant.
        """
    
    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a research task"""
        # Determine the search query based on the task and context
        search_query = self._extract_search_query(task, context)
        
        # Search for papers
        papers = await self._search_papers(search_query)
        
        # Analyze the relevance of each paper
        relevant_papers = await self._analyze_relevance(papers, task, context)
        
        return {
            "task": task,
            "search_query": search_query,
            "papers_found": len(papers),
            "relevant_papers": relevant_papers
        }
    
    def _extract_search_query(self, task: str, context: Dict[str, Any]) -> str:
        """Extract a search query from the task and context"""
        # If the context already contains a search query, use it
        if "search_query" in context:
            return context["search_query"]
        
        # If the task is a direct search query, use it
        if "search for" in task.lower() or "find papers" in task.lower():
            # Extract the query from the task
            match = re.search(r"search for (.+)$|find papers (about|on|related to) (.+)$", task.lower())
            if match:
                groups = match.groups()
                if groups[0]:
                    return groups[0]
                elif groups[2]:
                    return groups[2]
        
        # If the context contains a paper title or topic, use it
        if "title" in context:
            return context["title"]
        elif "topic" in context:
            return context["topic"]
        
        # Default to using the task as the query
        return task
    
    async def _search_papers(self, query: str) -> List[Dict[str, Any]]:
        """Search for papers using various sources"""
        papers = []
        
        # Search ArXiv
        arxiv_papers = await self._search_arxiv(query)
        papers.extend(arxiv_papers)
        
        # Search Semantic Scholar
        semantic_papers = await self._search_semantic_scholar(query)
        papers.extend(semantic_papers)
        
        # Deduplicate papers based on title
        unique_papers = {}
        for paper in papers:
            if paper["title"] not in unique_papers:
                unique_papers[paper["title"]] = paper
        
        return list(unique_papers.values())
    
    async def _search_arxiv(self, query: str) -> List[Dict[str, Any]]:
        """Search for papers on ArXiv"""
        try:
            # In a real implementation, we would use the ArXiv API
            # For now, we'll just return mock data
            current_year = datetime.now().year
            
            return [
                {
                    "title": f"Recent Advances in {query}",
                    "authors": "A. Researcher, B. Scientist",
                    "date": f"{current_year}-01-15",
                    "abstract": f"This paper presents recent advances in {query}, focusing on novel approaches and methodologies.",
                    "url": f"https://arxiv.org/abs/2301.12345",
                    "source": "arxiv",
                    "categories": ["cs.AI", "cs.LG"]
                },
                {
                    "title": f"A Survey of {query} Techniques",
                    "authors": "C. Expert, D. Scholar",
                    "date": f"{current_year-1}-11-30",
                    "abstract": f"This survey paper provides a comprehensive overview of {query} techniques, comparing their strengths and limitations.",
                    "url": f"https://arxiv.org/abs/2211.54321",
                    "source": "arxiv",
                    "categories": ["cs.CL", "cs.AI"]
                }
            ]
        except Exception as e:
            logger.error(f"Error searching ArXiv: {e}")
            return []
    
    async def _search_semantic_scholar(self, query: str) -> List[Dict[str, Any]]:
        """Search for papers on Semantic Scholar"""
        try:
            # In a real implementation, we would use the Semantic Scholar API
            # For now, we'll just return mock data
            current_year = datetime.now().year
            
            return [
                {
                    "title": f"Empirical Evaluation of {query} Methods",
                    "authors": "E. Evaluator, F. Tester",
                    "date": f"{current_year-1}-08-22",
                    "abstract": f"This paper presents an empirical evaluation of various {query} methods, highlighting their performance on benchmark datasets.",
                    "url": f"https://doi.org/10.1234/journal.{current_year-1}.789",
                    "source": "semantic_scholar",
                    "doi": f"10.1234/journal.{current_year-1}.789"
                }
            ]
        except Exception as e:
            logger.error(f"Error searching Semantic Scholar: {e}")
            return []
    
    async def _analyze_relevance(self, papers: List[Dict[str, Any]], task: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze the relevance of each paper to the task"""
        if not papers:
            return []
        
        # Create a prompt for the LLM to analyze relevance
        papers_json = json.dumps(papers, indent=2)
        prompt = f"""
        {self.system_prompt}
        
        Task: {task}
        
        Context: {json.dumps(context, indent=2)}
        
        Papers found:
        {papers_json}
        
        For each paper, analyze its relevance to the task and provide a relevance score from 1-10 and a brief explanation.
        Format your response as a JSON array of objects, each with the following fields:
        - title: The paper title
        - relevance_score: A number from 1-10
        - relevance_explanation: A brief explanation of why the paper is relevant
        - key_insights: The key insights or contributions of the paper
        """
        
        response = await self.router.route_request(
            task_type="analysis",
            prompt=prompt,
            complexity="medium"
        )
        
        # Parse the response to extract the relevance analysis
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        relevant_papers = []
        for i, paper in enumerate(papers):
            paper_with_relevance = paper.copy()
            paper_with_relevance["relevance_score"] = 8 - i  # Mock score, decreasing for each paper
            paper_with_relevance["relevance_explanation"] = f"This paper directly addresses {task} with novel approaches."
            paper_with_relevance["key_insights"] = [f"Insight 1 about {query}", f"Insight 2 about {query}"]
            relevant_papers.append(paper_with_relevance)
        
        # Sort by relevance score
        relevant_papers.sort(key=lambda p: p["relevance_score"], reverse=True)
        
        return relevant_papers
    
    async def search_by_keyword(self, keyword: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search for papers by keyword"""
        papers = await self._search_papers(keyword)
        
        # Limit the number of results
        return papers[:max_results]
    
    async def search_by_author(self, author: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search for papers by author"""
        # In a real implementation, we would search by author
        # For now, we'll just return mock data
        current_year = datetime.now().year
        
        papers = [
            {
                "title": f"Paper by {author} on Topic A",
                "authors": author,
                "date": f"{current_year}-03-10",
                "abstract": f"This paper by {author} explores Topic A in detail.",
                "url": f"https://doi.org/10.1234/journal.{current_year}.123",
                "source": "semantic_scholar",
                "doi": f"10.1234/journal.{current_year}.123"
            },
            {
                "title": f"Another Paper by {author} on Topic B",
                "authors": author,
                "date": f"{current_year-1}-11-05",
                "abstract": f"This paper by {author} investigates Topic B using novel methods.",
                "url": f"https://doi.org/10.1234/journal.{current_year-1}.456",
                "source": "semantic_scholar",
                "doi": f"10.1234/journal.{current_year-1}.456"
            }
        ]
        
        return papers[:max_results]
    
    async def search_by_date_range(self, keyword: str, start_date: str, end_date: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search for papers by keyword within a date range"""
        # In a real implementation, we would search by date range
        # For now, we'll just return mock data
        papers = await self._search_papers(keyword)
        
        # Filter by date range
        filtered_papers = []
        for paper in papers:
            paper_date = paper.get("date", "")
            if paper_date and start_date <= paper_date <= end_date:
                filtered_papers.append(paper)
        
        return filtered_papers[:max_results]
    
    async def get_paper_details(self, paper_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific paper"""
        # In a real implementation, we would fetch paper details by ID
        # For now, we'll just return mock data
        current_year = datetime.now().year
        
        return {
            "id": paper_id,
            "title": f"Detailed Paper {paper_id}",
            "authors": "G. Researcher, H. Academic",
            "date": f"{current_year}-02-20",
            "abstract": "This is a detailed abstract of the paper, explaining its methodology and findings.",
            "url": f"https://doi.org/10.1234/journal.{current_year}.{paper_id}",
            "source": "semantic_scholar",
            "doi": f"10.1234/journal.{current_year}.{paper_id}",
            "citations": 42,
            "references": 35,
            "full_text_available": True
        }