import logging
import os
from typing import Dict, List, Any, Optional, Union
import json
from datetime import datetime
import uuid

# For PostgreSQL
try:
    import psycopg2
    from psycopg2.extras import Json as PsycopgJson
except ImportError:
    logging.warning("psycopg2 not installed. PostgreSQL database will not be available.")

# For ChromaDB
try:
    import chromadb
    from chromadb.config import Settings
except ImportError:
    logging.warning("chromadb not installed. Vector database will not be available.")

logger = logging.getLogger(__name__)

class Database:
    """Database utility for storing papers and workflow data"""
    
    def __init__(self, postgres_url: Optional[str] = None, chroma_path: str = "./chroma_db"):
        self.postgres_url = postgres_url
        self.chroma_path = chroma_path
        self.pg_conn = None
        self.chroma_client = None
        
        # Initialize the databases
        self._init_postgres()
        self._init_chromadb()
    
    def _init_postgres(self) -> None:
        """Initialize the PostgreSQL database"""
        if not self.postgres_url:
            logger.warning("PostgreSQL URL not provided. Using in-memory storage instead.")
            # Use in-memory storage as a fallback
            self.papers = {}
            self.workflows = {}
            self.agent_executions = {}
            return
        
        try:
            # Check if psycopg2 is available
            if 'psycopg2' not in globals():
                raise ImportError("psycopg2 is required for PostgreSQL database")
            
            # Connect to the database
            self.pg_conn = psycopg2.connect(self.postgres_url)
            
            # Create the tables if they don't exist
            with self.pg_conn.cursor() as cur:
                # Create the papers table
                cur.execute("""
                CREATE TABLE IF NOT EXISTS papers (
                    id TEXT PRIMARY KEY,
                    source TEXT,
                    source_id TEXT,
                    title TEXT,
                    authors JSONB,
                    abstract TEXT,
                    publication_date TEXT,
                    journal TEXT,
                    doi TEXT,
                    url TEXT,
                    full_text TEXT,
                    sections JSONB,
                    figures JSONB,
                    tables JSONB,
                    references JSONB,
                    processed_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)
                
                # Create the workflows table
                cur.execute("""
                CREATE TABLE IF NOT EXISTS workflows (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    description TEXT,
                    nodes JSONB,
                    edges JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)
                
                # Create the agent_executions table
                cur.execute("""
                CREATE TABLE IF NOT EXISTS agent_executions (
                    id TEXT PRIMARY KEY,
                    agent_type TEXT,
                    task TEXT,
                    context JSONB,
                    result JSONB,
                    started_at TIMESTAMP,
                    completed_at TIMESTAMP,
                    status TEXT,
                    error TEXT
                )
                """)
                
                # Commit the changes
                self.pg_conn.commit()
                
            logger.info("PostgreSQL database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing PostgreSQL database: {str(e)}")
            # Use in-memory storage as a fallback
            self.papers = {}
            self.workflows = {}
            self.agent_executions = {}
    
    def _init_chromadb(self) -> None:
        """Initialize the ChromaDB vector database"""
        try:
            # Check if chromadb is available
            if 'chromadb' not in globals():
                raise ImportError("chromadb is required for vector database")
            
            # Create the directory if it doesn't exist
            os.makedirs(self.chroma_path, exist_ok=True)
            
            # Initialize the client
            self.chroma_client = chromadb.PersistentClient(path=self.chroma_path)
            
            # Create the collections if they don't exist
            try:
                self.paper_collection = self.chroma_client.get_collection("papers")
                logger.info("ChromaDB paper collection already exists")
            except ValueError:
                self.paper_collection = self.chroma_client.create_collection(
                    name="papers",
                    metadata={"description": "Research paper embeddings"}
                )
                logger.info("ChromaDB paper collection created")
            
            try:
                self.section_collection = self.chroma_client.get_collection("paper_sections")
                logger.info("ChromaDB paper section collection already exists")
            except ValueError:
                self.section_collection = self.chroma_client.create_collection(
                    name="paper_sections",
                    metadata={"description": "Research paper section embeddings"}
                )
                logger.info("ChromaDB paper section collection created")
            
            logger.info("ChromaDB initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing ChromaDB: {str(e)}")
            self.chroma_client = None
    
    async def store_paper(self, paper: Dict[str, Any]) -> str:
        """Store a paper in the database"""
        paper_id = paper.get("id", str(uuid.uuid4()))
        
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Insert the paper into the database
                    cur.execute("""
                    INSERT INTO papers (
                        id, source, source_id, title, authors, abstract, publication_date,
                        journal, doi, url, full_text, sections, figures, tables, references, processed_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        source = EXCLUDED.source,
                        source_id = EXCLUDED.source_id,
                        title = EXCLUDED.title,
                        authors = EXCLUDED.authors,
                        abstract = EXCLUDED.abstract,
                        publication_date = EXCLUDED.publication_date,
                        journal = EXCLUDED.journal,
                        doi = EXCLUDED.doi,
                        url = EXCLUDED.url,
                        full_text = EXCLUDED.full_text,
                        sections = EXCLUDED.sections,
                        figures = EXCLUDED.figures,
                        tables = EXCLUDED.tables,
                        references = EXCLUDED.references,
                        processed_at = EXCLUDED.processed_at
                    """, (
                        paper_id,
                        paper.get("source", ""),
                        paper.get("source_id", ""),
                        paper.get("title", ""),
                        PsycopgJson(paper.get("authors", [])),
                        paper.get("abstract", ""),
                        paper.get("publication_date", ""),
                        paper.get("journal", ""),
                        paper.get("doi", ""),
                        paper.get("url", ""),
                        paper.get("full_text", ""),
                        PsycopgJson(paper.get("sections", [])),
                        PsycopgJson(paper.get("figures", [])),
                        PsycopgJson(paper.get("tables", [])),
                        PsycopgJson(paper.get("references", [])),
                        datetime.now()
                    ))
                    
                    # Commit the changes
                    self.pg_conn.commit()
                    
            except Exception as e:
                logger.error(f"Error storing paper in PostgreSQL: {str(e)}")
                # Rollback the transaction
                if self.pg_conn:
                    self.pg_conn.rollback()
                
                # Use in-memory storage as a fallback
                self.papers[paper_id] = paper
        else:
            # Use in-memory storage
            self.papers[paper_id] = paper
        
        # Store the paper embedding in ChromaDB if available
        if self.chroma_client and self.paper_collection:
            try:
                # Create a text representation of the paper for embedding
                paper_text = f"Title: {paper.get('title', '')}\n"
                paper_text += f"Authors: {', '.join(paper.get('authors', []))}\n"
                paper_text += f"Abstract: {paper.get('abstract', '')}\n"
                
                # Add the paper to the collection
                self.paper_collection.add(
                    ids=[paper_id],
                    documents=[paper_text],
                    metadatas=[{
                        "title": paper.get("title", ""),
                        "authors": ", ".join(paper.get("authors", [])),
                        "source": paper.get("source", ""),
                        "publication_date": paper.get("publication_date", "")
                    }]
                )
                
                # Store the paper sections if available
                sections = paper.get("sections", [])
                if sections:
                    section_ids = []
                    section_texts = []
                    section_metadatas = []
                    
                    for i, section in enumerate(sections):
                        section_id = f"{paper_id}_section_{i}"
                        section_name = section.get("name", f"Section {i}")
                        section_content = section.get("content", "")
                        
                        section_ids.append(section_id)
                        section_texts.append(f"{section_name}\n{section_content}")
                        section_metadatas.append({
                            "paper_id": paper_id,
                            "paper_title": paper.get("title", ""),
                            "section_name": section_name,
                            "section_index": i
                        })
                    
                    # Add the sections to the collection
                    self.section_collection.add(
                        ids=section_ids,
                        documents=section_texts,
                        metadatas=section_metadatas
                    )
                
            except Exception as e:
                logger.error(f"Error storing paper in ChromaDB: {str(e)}")
        
        return paper_id
    
    async def get_paper(self, paper_id: str) -> Optional[Dict[str, Any]]:
        """Get a paper from the database by ID"""
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Query the paper from the database
                    cur.execute("""
                    SELECT id, source, source_id, title, authors, abstract, publication_date,
                           journal, doi, url, full_text, sections, figures, tables, references, processed_at
                    FROM papers
                    WHERE id = %s
                    """, (paper_id,))
                    
                    row = cur.fetchone()
                    
                    if row:
                        # Convert the row to a paper object
                        paper = {
                            "id": row[0],
                            "source": row[1],
                            "source_id": row[2],
                            "title": row[3],
                            "authors": row[4],
                            "abstract": row[5],
                            "publication_date": row[6],
                            "journal": row[7],
                            "doi": row[8],
                            "url": row[9],
                            "full_text": row[10],
                            "sections": row[11],
                            "figures": row[12],
                            "tables": row[13],
                            "references": row[14],
                            "processed_at": row[15].isoformat() if row[15] else None
                        }
                        
                        return paper
                    
                    return None
                    
            except Exception as e:
                logger.error(f"Error getting paper from PostgreSQL: {str(e)}")
                # Fallback to in-memory storage
                return self.papers.get(paper_id)
        else:
            # Use in-memory storage
            return self.papers.get(paper_id)
    
    async def search_papers(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for papers in the database"""
        # Try to use ChromaDB for semantic search if available
        if self.chroma_client and self.paper_collection:
            try:
                # Perform a semantic search
                results = self.paper_collection.query(
                    query_texts=[query],
                    n_results=limit
                )
                
                # Get the paper IDs from the results
                paper_ids = results.get("ids", [[]])[0]
                
                # Fetch the papers from the database
                papers = []
                for paper_id in paper_ids:
                    paper = await self.get_paper(paper_id)
                    if paper:
                        papers.append(paper)
                
                return papers
                
            except Exception as e:
                logger.error(f"Error searching papers in ChromaDB: {str(e)}")
                # Fallback to PostgreSQL or in-memory search
        
        # Try to use PostgreSQL for keyword search if available
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Perform a keyword search
                    cur.execute("""
                    SELECT id, source, source_id, title, authors, abstract, publication_date,
                           journal, doi, url
                    FROM papers
                    WHERE title ILIKE %s OR abstract ILIKE %s
                    ORDER BY processed_at DESC
                    LIMIT %s
                    """, (f"%{query}%", f"%{query}%", limit))
                    
                    rows = cur.fetchall()
                    
                    # Convert the rows to paper objects
                    papers = []
                    for row in rows:
                        paper = {
                            "id": row[0],
                            "source": row[1],
                            "source_id": row[2],
                            "title": row[3],
                            "authors": row[4],
                            "abstract": row[5],
                            "publication_date": row[6],
                            "journal": row[7],
                            "doi": row[8],
                            "url": row[9]
                        }
                        
                        papers.append(paper)
                    
                    return papers
                    
            except Exception as e:
                logger.error(f"Error searching papers in PostgreSQL: {str(e)}")
                # Fallback to in-memory search
        
        # Use in-memory search
        papers = []
        query_lower = query.lower()
        
        for paper_id, paper in self.papers.items():
            # Check if the query matches the title or abstract
            title = paper.get("title", "").lower()
            abstract = paper.get("abstract", "").lower()
            
            if query_lower in title or query_lower in abstract:
                # Create a simplified paper object
                simplified_paper = {
                    "id": paper.get("id", ""),
                    "source": paper.get("source", ""),
                    "source_id": paper.get("source_id", ""),
                    "title": paper.get("title", ""),
                    "authors": paper.get("authors", []),
                    "abstract": paper.get("abstract", ""),
                    "publication_date": paper.get("publication_date", ""),
                    "journal": paper.get("journal", ""),
                    "doi": paper.get("doi", ""),
                    "url": paper.get("url", "")
                }
                
                papers.append(simplified_paper)
                
                # Limit the results
                if len(papers) >= limit:
                    break
        
        return papers
    
    async def store_workflow(self, workflow: Dict[str, Any]) -> str:
        """Store a workflow in the database"""
        workflow_id = workflow.get("id", str(uuid.uuid4()))
        
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Insert the workflow into the database
                    cur.execute("""
                    INSERT INTO workflows (
                        id, name, description, nodes, edges, created_at, updated_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        name = EXCLUDED.name,
                        description = EXCLUDED.description,
                        nodes = EXCLUDED.nodes,
                        edges = EXCLUDED.edges,
                        updated_at = EXCLUDED.updated_at
                    """, (
                        workflow_id,
                        workflow.get("name", ""),
                        workflow.get("description", ""),
                        PsycopgJson(workflow.get("nodes", [])),
                        PsycopgJson(workflow.get("edges", [])),
                        datetime.now(),
                        datetime.now()
                    ))
                    
                    # Commit the changes
                    self.pg_conn.commit()
                    
            except Exception as e:
                logger.error(f"Error storing workflow in PostgreSQL: {str(e)}")
                # Rollback the transaction
                if self.pg_conn:
                    self.pg_conn.rollback()
                
                # Use in-memory storage as a fallback
                self.workflows[workflow_id] = workflow
        else:
            # Use in-memory storage
            self.workflows[workflow_id] = workflow
        
        return workflow_id
    
    async def get_workflow(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get a workflow from the database by ID"""
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Query the workflow from the database
                    cur.execute("""
                    SELECT id, name, description, nodes, edges, created_at, updated_at
                    FROM workflows
                    WHERE id = %s
                    """, (workflow_id,))
                    
                    row = cur.fetchone()
                    
                    if row:
                        # Convert the row to a workflow object
                        workflow = {
                            "id": row[0],
                            "name": row[1],
                            "description": row[2],
                            "nodes": row[3],
                            "edges": row[4],
                            "created_at": row[5].isoformat() if row[5] else None,
                            "updated_at": row[6].isoformat() if row[6] else None
                        }
                        
                        return workflow
                    
                    return None
                    
            except Exception as e:
                logger.error(f"Error getting workflow from PostgreSQL: {str(e)}")
                # Fallback to in-memory storage
                return self.workflows.get(workflow_id)
        else:
            # Use in-memory storage
            return self.workflows.get(workflow_id)
    
    async def list_workflows(self, limit: int = 100) -> List[Dict[str, Any]]:
        """List all workflows in the database"""
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Query the workflows from the database
                    cur.execute("""
                    SELECT id, name, description, created_at, updated_at
                    FROM workflows
                    ORDER BY updated_at DESC
                    LIMIT %s
                    """, (limit,))
                    
                    rows = cur.fetchall()
                    
                    # Convert the rows to workflow objects
                    workflows = []
                    for row in rows:
                        workflow = {
                            "id": row[0],
                            "name": row[1],
                            "description": row[2],
                            "created_at": row[3].isoformat() if row[3] else None,
                            "updated_at": row[4].isoformat() if row[4] else None
                        }
                        
                        workflows.append(workflow)
                    
                    return workflows
                    
            except Exception as e:
                logger.error(f"Error listing workflows from PostgreSQL: {str(e)}")
                # Fallback to in-memory storage
                return list(self.workflows.values())[:limit]
        else:
            # Use in-memory storage
            return list(self.workflows.values())[:limit]
    
    async def delete_workflow(self, workflow_id: str) -> bool:
        """Delete a workflow from the database by ID"""
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Delete the workflow from the database
                    cur.execute("""
                    DELETE FROM workflows
                    WHERE id = %s
                    RETURNING id
                    """, (workflow_id,))
                    
                    row = cur.fetchone()
                    
                    # Commit the changes
                    self.pg_conn.commit()
                    
                    return row is not None
                    
            except Exception as e:
                logger.error(f"Error deleting workflow from PostgreSQL: {str(e)}")
                # Rollback the transaction
                if self.pg_conn:
                    self.pg_conn.rollback()
                
                # Fallback to in-memory storage
                if workflow_id in self.workflows:
                    del self.workflows[workflow_id]
                    return True
                return False
        else:
            # Use in-memory storage
            if workflow_id in self.workflows:
                del self.workflows[workflow_id]
                return True
            return False
    
    async def store_agent_execution(self, execution: Dict[str, Any]) -> str:
        """Store an agent execution in the database"""
        execution_id = execution.get("id", str(uuid.uuid4()))
        
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Insert the execution into the database
                    cur.execute("""
                    INSERT INTO agent_executions (
                        id, agent_type, task, context, result, started_at, completed_at, status, error
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        result = EXCLUDED.result,
                        completed_at = EXCLUDED.completed_at,
                        status = EXCLUDED.status,
                        error = EXCLUDED.error
                    """, (
                        execution_id,
                        execution.get("agent_type", ""),
                        execution.get("task", ""),
                        PsycopgJson(execution.get("context", {})),
                        PsycopgJson(execution.get("result", {})),
                        execution.get("started_at"),
                        execution.get("completed_at"),
                        execution.get("status", ""),
                        execution.get("error", "")
                    ))
                    
                    # Commit the changes
                    self.pg_conn.commit()
                    
            except Exception as e:
                logger.error(f"Error storing agent execution in PostgreSQL: {str(e)}")
                # Rollback the transaction
                if self.pg_conn:
                    self.pg_conn.rollback()
                
                # Use in-memory storage as a fallback
                self.agent_executions[execution_id] = execution
        else:
            # Use in-memory storage
            self.agent_executions[execution_id] = execution
        
        return execution_id
    
    async def get_agent_execution(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get an agent execution from the database by ID"""
        if self.pg_conn:
            try:
                with self.pg_conn.cursor() as cur:
                    # Query the execution from the database
                    cur.execute("""
                    SELECT id, agent_type, task, context, result, started_at, completed_at, status, error
                    FROM agent_executions
                    WHERE id = %s
                    """, (execution_id,))
                    
                    row = cur.fetchone()
                    
                    if row:
                        # Convert the row to an execution object
                        execution = {
                            "id": row[0],
                            "agent_type": row[1],
                            "task": row[2],
                            "context": row[3],
                            "result": row[4],
                            "started_at": row[5].isoformat() if row[5] else None,
                            "completed_at": row[6].isoformat() if row[6] else None,
                            "status": row[7],
                            "error": row[8]
                        }
                        
                        return execution
                    
                    return None
                    
            except Exception as e:
                logger.error(f"Error getting agent execution from PostgreSQL: {str(e)}")
                # Fallback to in-memory storage
                return self.agent_executions.get(execution_id)
        else:
            # Use in-memory storage
            return self.agent_executions.get(execution_id)
    
    def close(self) -> None:
        """Close the database connections"""
        if self.pg_conn:
            self.pg_conn.close()
            self.pg_conn = None
        
        # ChromaDB doesn't need explicit closing