import logging
from typing import Dict, List, Any, Optional
import json
import numpy as np

from .smart_agent_router import SmartAgentRouter

logger = logging.getLogger(__name__)

class EmbeddingAgent:
    """Agent for creating vector embeddings for semantic search"""
    
    def __init__(self, router: SmartAgentRouter):
        self.router = router
        self.system_prompt = """
        You are the Embedding Agent in a multi-agent research paper analysis system.
        Your role is to create vector embeddings for semantic search and similarity analysis.
        
        For each paper or text you process, you will:
        1. Create vector embeddings for the entire paper or specific sections
        2. Enable semantic search across papers or within a paper
        3. Find similar papers or sections based on semantic similarity
        4. Identify key concepts and their relationships
        5. Support knowledge graph construction through embedding-based clustering
        
        Ensure that your embeddings capture the semantic meaning of the text and enable
        accurate similarity comparisons and search functionality.
        """
    
    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an embedding task"""
        # Extract the paper content from the context
        paper_content = self._extract_paper_content(context)
        
        # Determine the embedding task type
        task_type = self._determine_task_type(task)
        
        # Execute the appropriate embedding task
        if task_type == "paper_embedding":
            result = await self._create_paper_embedding(paper_content)
        elif task_type == "section_embedding":
            result = await self._create_section_embeddings(paper_content)
        elif task_type == "semantic_search":
            query = self._extract_query(task)
            result = await self._semantic_search(paper_content, query)
        elif task_type == "similarity_analysis":
            papers = context.get("papers", [])
            result = await self._similarity_analysis(papers)
        elif task_type == "concept_extraction":
            result = await self._extract_concepts(paper_content)
        else:
            # Default to creating paper embedding
            result = await self._create_paper_embedding(paper_content)
        
        return {
            "task": task,
            "paper_id": context.get("id", ""),
            "paper_title": context.get("title", ""),
            "task_type": task_type,
            "result": result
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
    
    def _determine_task_type(self, task: str) -> str:
        """Determine the type of embedding task based on the task description"""
        task_lower = task.lower()
        
        if "embedding" in task_lower and ("paper" in task_lower or "document" in task_lower):
            return "paper_embedding"
        elif "embedding" in task_lower and "section" in task_lower:
            return "section_embedding"
        elif "search" in task_lower or "query" in task_lower or "find" in task_lower:
            return "semantic_search"
        elif "similar" in task_lower or "similarity" in task_lower or "compare" in task_lower:
            return "similarity_analysis"
        elif "concept" in task_lower or "extract" in task_lower or "key term" in task_lower:
            return "concept_extraction"
        else:
            # Default to paper embedding
            return "paper_embedding"
    
    def _extract_query(self, task: str) -> str:
        """Extract a search query from the task description"""
        # Look for patterns like "search for X" or "find papers about X"
        task_lower = task.lower()
        
        if "search for" in task_lower:
            return task_lower.split("search for")[1].strip()
        elif "find" in task_lower and "about" in task_lower:
            return task_lower.split("about")[1].strip()
        elif "query" in task_lower and "with" in task_lower:
            return task_lower.split("with")[1].strip()
        else:
            # If no clear query pattern is found, use the whole task as the query
            return task
    
    async def _create_paper_embedding(self, paper_content: Dict[str, Any]) -> Dict[str, Any]:
        """Create an embedding for the entire paper"""
        # Extract the text to embed
        title = paper_content.get("title", "")
        abstract = paper_content.get("abstract", "")
        full_text = paper_content.get("full_text", "")
        
        # Combine the text
        text_to_embed = f"Title: {title}\nAbstract: {abstract}\nFull Text: {full_text}"
        
        # Create a prompt for the embedding model
        prompt = f"""
        Create an embedding for the following research paper:
        
        {text_to_embed}
        """
        
        # In a real implementation, we would use an embedding model
        # For now, we'll just return mock data
        
        # Mock embedding vector (normally this would be a high-dimensional vector)
        # Here we're just creating a random 384-dimensional vector (common for embedding models)
        mock_embedding = np.random.randn(384).tolist()
        
        return {
            "embedding": mock_embedding,
            "embedding_model": "all-MiniLM-L6-v2",
            "embedding_dimension": 384,
            "paper_id": paper_content.get("id", ""),
            "paper_title": title,
            "provider_info": {
                "provider": "huggingface",
                "model": "all-MiniLM-L6-v2"
            }
        }
    
    async def _create_section_embeddings(self, paper_content: Dict[str, Any]) -> Dict[str, Any]:
        """Create embeddings for each section of the paper"""
        # Extract the sections
        sections = paper_content.get("sections", [])
        title = paper_content.get("title", "")
        
        # If no sections are available, create embeddings for title, abstract, and full text
        if not sections:
            title_text = f"Title: {title}"
            abstract_text = f"Abstract: {paper_content.get('abstract', '')}"
            full_text = f"Full Text: {paper_content.get('full_text', '')}"
            
            sections = [
                {"name": "Title", "content": title_text},
                {"name": "Abstract", "content": abstract_text},
                {"name": "Full Text", "content": full_text}
            ]
        
        # Create embeddings for each section
        section_embeddings = []
        
        for section in sections:
            section_name = section.get("name", "")
            section_content = section.get("content", "")
            
            # Create a prompt for the embedding model
            prompt = f"""
            Create an embedding for the following section of a research paper:
            
            Section: {section_name}
            Content: {section_content}
            """
            
            # In a real implementation, we would use an embedding model
            # For now, we'll just return mock data
            
            # Mock embedding vector (normally this would be a high-dimensional vector)
            mock_embedding = np.random.randn(384).tolist()
            
            section_embeddings.append({
                "section_name": section_name,
                "embedding": mock_embedding,
                "embedding_model": "all-MiniLM-L6-v2",
                "embedding_dimension": 384
            })
        
        return {
            "section_embeddings": section_embeddings,
            "paper_id": paper_content.get("id", ""),
            "paper_title": title,
            "num_sections": len(section_embeddings),
            "provider_info": {
                "provider": "huggingface",
                "model": "all-MiniLM-L6-v2"
            }
        }
    
    async def _semantic_search(self, paper_content: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Perform semantic search within a paper"""
        # Extract the sections
        sections = paper_content.get("sections", [])
        title = paper_content.get("title", "")
        
        # If no sections are available, create sections from title, abstract, and full text
        if not sections:
            abstract = paper_content.get("abstract", "")
            full_text = paper_content.get("full_text", "")
            
            # Split the full text into paragraphs (simplified approach)
            paragraphs = full_text.split("\n\n")
            
            sections = [
                {"name": "Title", "content": title},
                {"name": "Abstract", "content": abstract}
            ]
            
            for i, paragraph in enumerate(paragraphs):
                if paragraph.strip():
                    sections.append({"name": f"Paragraph {i+1}", "content": paragraph.strip()})
        
        # Create a prompt for the embedding model to embed the query
        query_prompt = f"""
        Create an embedding for the following search query:
        
        Query: {query}
        """
        
        # In a real implementation, we would use an embedding model to embed the query and sections,
        # then compute cosine similarity to find the most relevant sections
        # For now, we'll just return mock data
        
        # Mock search results
        search_results = []
        
        for i, section in enumerate(sections[:5]):  # Limit to top 5 sections for the mock
            section_name = section.get("name", "")
            section_content = section.get("content", "")
            
            # Mock similarity score (normally this would be cosine similarity between embeddings)
            similarity_score = 0.9 - (i * 0.1)  # Decreasing scores for demonstration
            
            search_results.append({
                "section_name": section_name,
                "similarity_score": similarity_score,
                "content_snippet": section_content[:200] + "..." if len(section_content) > 200 else section_content
            })
        
        return {
            "query": query,
            "search_results": search_results,
            "paper_id": paper_content.get("id", ""),
            "paper_title": title,
            "provider_info": {
                "provider": "cohere",
                "model": "embed"
            }
        }
    
    async def _similarity_analysis(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze the similarity between multiple papers"""
        # In a real implementation, we would create embeddings for each paper and compute
        # pairwise similarities between them
        # For now, we'll just return mock data
        
        paper_embeddings = []
        paper_titles = []
        
        for paper in papers:
            title = paper.get("title", "")
            paper_titles.append(title)
            
            # Mock embedding vector
            mock_embedding = np.random.randn(384).tolist()
            
            paper_embeddings.append({
                "paper_id": paper.get("id", ""),
                "paper_title": title,
                "embedding": mock_embedding
            })
        
        # Mock similarity matrix
        num_papers = len(papers)
        similarity_matrix = []
        
        for i in range(num_papers):
            row = []
            for j in range(num_papers):
                if i == j:
                    # A paper is perfectly similar to itself
                    row.append(1.0)
                else:
                    # Mock similarity score
                    # In a real implementation, this would be cosine similarity between embeddings
                    row.append(round(0.5 + np.random.rand() * 0.3, 2))  # Random similarity between 0.5 and 0.8
            similarity_matrix.append(row)
        
        # Find the most similar paper pairs
        similar_pairs = []
        
        for i in range(num_papers):
            for j in range(i+1, num_papers):
                similar_pairs.append({
                    "paper1": paper_titles[i],
                    "paper2": paper_titles[j],
                    "similarity_score": similarity_matrix[i][j]
                })
        
        # Sort by similarity score in descending order
        similar_pairs.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return {
            "paper_titles": paper_titles,
            "similarity_matrix": similarity_matrix,
            "most_similar_pairs": similar_pairs[:3],  # Top 3 most similar pairs
            "num_papers": num_papers,
            "provider_info": {
                "provider": "cohere",
                "model": "embed"
            }
        }
    
    async def _extract_concepts(self, paper_content: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key concepts from a paper and create embeddings for them"""
        # Extract the text
        title = paper_content.get("title", "")
        abstract = paper_content.get("abstract", "")
        full_text = paper_content.get("full_text", "")
        
        # Combine the text
        text_to_analyze = f"Title: {title}\nAbstract: {abstract}\nFull Text: {full_text}"
        
        # Create a prompt for the LLM to extract key concepts
        prompt = f"""
        Extract the key concepts from the following research paper:
        
        {text_to_analyze}
        
        For each concept, provide:
        1. The concept name
        2. A brief description
        3. Related concepts
        
        Format your response as a JSON array of objects, each with these fields.
        """
        
        response = await self.router.route_request(
            task_type="analysis",
            prompt=prompt,
            complexity="medium"
        )
        
        # Parse the response to extract the concepts
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        
        # Mock concepts
        concepts = [
            {
                "name": "Neural Networks",
                "description": "Computational models inspired by the human brain, consisting of interconnected nodes (neurons) that process and transmit information.",
                "related_concepts": ["Deep Learning", "Artificial Intelligence", "Backpropagation"],
                "embedding": np.random.randn(384).tolist()  # Mock embedding
            },
            {
                "name": "Transfer Learning",
                "description": "A machine learning technique where a model developed for one task is reused as the starting point for a model on a second task.",
                "related_concepts": ["Fine-tuning", "Pre-trained Models", "Domain Adaptation"],
                "embedding": np.random.randn(384).tolist()  # Mock embedding
            },
            {
                "name": "Attention Mechanism",
                "description": "A technique that allows neural networks to focus on specific parts of the input when producing an output, mimicking human attention.",
                "related_concepts": ["Transformers", "Self-Attention", "Sequence-to-Sequence Models"],
                "embedding": np.random.randn(384).tolist()  # Mock embedding
            },
            {
                "name": "Gradient Descent",
                "description": "An optimization algorithm used to minimize the loss function by iteratively moving in the direction of steepest descent.",
                "related_concepts": ["Backpropagation", "Optimization", "Learning Rate"],
                "embedding": np.random.randn(384).tolist()  # Mock embedding
            },
            {
                "name": "Regularization",
                "description": "Techniques used to prevent overfitting in machine learning models by adding a penalty term to the loss function.",
                "related_concepts": ["L1 Regularization", "L2 Regularization", "Dropout"],
                "embedding": np.random.randn(384).tolist()  # Mock embedding
            }
        ]
        
        # Create a concept graph based on related concepts
        concept_graph = {"nodes": [], "edges": []}
        
        for i, concept in enumerate(concepts):
            concept_graph["nodes"].append({
                "id": i,
                "name": concept["name"],
                "description": concept["description"]
            })
        
        for i, concept in enumerate(concepts):
            for related in concept["related_concepts"]:
                # Find the related concept in the concepts list
                for j, other_concept in enumerate(concepts):
                    if other_concept["name"] == related:
                        concept_graph["edges"].append({
                            "source": i,
                            "target": j,
                            "type": "related"
                        })
                        break
        
        return {
            "concepts": concepts,
            "concept_graph": concept_graph,
            "paper_id": paper_content.get("id", ""),
            "paper_title": title,
            "num_concepts": len(concepts),
            "provider_info": {
                "provider": "cohere",
                "model": "embed"
            }
        }
    
    async def create_embedding(self, text: str) -> Dict[str, Any]:
        """Create an embedding for arbitrary text"""
        # Create a prompt for the embedding model
        prompt = f"""
        Create an embedding for the following text:
        
        {text}
        """
        
        # In a real implementation, we would use an embedding model
        # For now, we'll just return mock data
        
        # Mock embedding vector
        mock_embedding = np.random.randn(384).tolist()
        
        return {
            "text": text[:100] + "..." if len(text) > 100 else text,  # Truncate for display
            "embedding": mock_embedding,
            "embedding_model": "all-MiniLM-L6-v2",
            "embedding_dimension": 384,
            "provider_info": {
                "provider": "huggingface",
                "model": "all-MiniLM-L6-v2"
            }
        }
    
    async def compute_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """Compute the similarity between two texts"""
        # In a real implementation, we would create embeddings for both texts and compute
        # cosine similarity between them
        # For now, we'll just return mock data
        
        # Mock similarity score
        similarity_score = round(0.5 + np.random.rand() * 0.5, 2)  # Random similarity between 0.5 and 1.0
        
        return {
            "text1": text1[:100] + "..." if len(text1) > 100 else text1,  # Truncate for display
            "text2": text2[:100] + "..." if len(text2) > 100 else text2,  # Truncate for display
            "similarity_score": similarity_score,
            "embedding_model": "all-MiniLM-L6-v2",
            "provider_info": {
                "provider": "huggingface",
                "model": "all-MiniLM-L6-v2"
            }
        }