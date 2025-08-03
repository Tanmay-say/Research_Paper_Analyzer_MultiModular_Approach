import logging
import os
import json
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import uuid

# For PDF processing
try:
    import fitz  # PyMuPDF
except ImportError:
    logging.warning("PyMuPDF not installed. PDF processing will not be available.")

# For web requests
import requests
from urllib.parse import urlparse, quote

logger = logging.getLogger(__name__)

class PaperProcessor:
    """Utility for processing research papers from various sources"""
    
    def __init__(self, upload_dir: str = "uploads"):
        self.upload_dir = upload_dir
        
        # Create the upload directory if it doesn't exist
        os.makedirs(upload_dir, exist_ok=True)
    
    async def process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process a PDF file and extract its content"""
        try:
            # Check if PyMuPDF is available
            if 'fitz' not in globals():
                raise ImportError("PyMuPDF is required for PDF processing")
            
            # Open the PDF file
            doc = fitz.open(file_path)
            
            # Extract metadata
            metadata = self._extract_pdf_metadata(doc)
            
            # Extract text content
            content = self._extract_pdf_content(doc)
            
            # Extract sections
            sections = self._extract_pdf_sections(doc)
            
            # Extract figures and tables
            figures, tables = self._extract_pdf_figures_tables(doc)
            
            # Extract references
            references = self._extract_pdf_references(doc)
            
            # Close the document
            doc.close()
            
            # Create a unique ID for the paper
            paper_id = str(uuid.uuid4())
            
            # Create the paper object
            paper = {
                "id": paper_id,
                "source": "upload",
                "source_id": os.path.basename(file_path),
                "title": metadata.get("title", ""),
                "authors": metadata.get("authors", []),
                "abstract": metadata.get("abstract", ""),
                "publication_date": metadata.get("publication_date", ""),
                "journal": metadata.get("journal", ""),
                "doi": metadata.get("doi", ""),
                "url": metadata.get("url", ""),
                "full_text": content,
                "sections": sections,
                "figures": figures,
                "tables": tables,
                "references": references,
                "processed_at": datetime.now().isoformat()
            }
            
            return paper
            
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            raise
    
    def _extract_pdf_metadata(self, doc) -> Dict[str, Any]:
        """Extract metadata from a PDF document"""
        metadata = {}
        
        # Extract built-in metadata
        pdf_metadata = doc.metadata
        
        if pdf_metadata:
            metadata["title"] = pdf_metadata.get("title", "")
            metadata["authors"] = self._parse_authors(pdf_metadata.get("author", ""))
            metadata["subject"] = pdf_metadata.get("subject", "")
            metadata["keywords"] = pdf_metadata.get("keywords", "")
            metadata["creator"] = pdf_metadata.get("creator", "")
            metadata["producer"] = pdf_metadata.get("producer", "")
        
        # If title is empty, try to extract it from the first page
        if not metadata.get("title"):
            first_page = doc[0]
            text = first_page.get_text("text")
            lines = text.split("\n")
            
            # Assume the first non-empty line is the title
            for line in lines:
                if line.strip():
                    metadata["title"] = line.strip()
                    break
        
        # Try to extract the abstract
        abstract = self._extract_abstract(doc)
        if abstract:
            metadata["abstract"] = abstract
        
        # Try to extract DOI
        doi = self._extract_doi(doc)
        if doi:
            metadata["doi"] = doi
        
        # Try to extract publication date
        pub_date = self._extract_publication_date(doc)
        if pub_date:
            metadata["publication_date"] = pub_date
        
        # Try to extract journal name
        journal = self._extract_journal(doc)
        if journal:
            metadata["journal"] = journal
        
        return metadata
    
    def _parse_authors(self, authors_str: str) -> List[str]:
        """Parse author string into a list of authors"""
        if not authors_str:
            return []
        
        # Split by common separators
        for sep in [", ", "; ", " and "]:
            if sep in authors_str:
                return [author.strip() for author in authors_str.split(sep) if author.strip()]
        
        # If no separators found, return the whole string as a single author
        return [authors_str.strip()]
    
    def _extract_abstract(self, doc) -> str:
        """Extract the abstract from a PDF document"""
        # Get text from the first few pages
        text = ""
        for i in range(min(2, len(doc))):
            text += doc[i].get_text("text")
        
        # Look for the abstract section
        abstract_patterns = [
            r"(?i)abstract[\s]*\n([^\n]+(?:\n[^\n]+)*?)\n[\s]*(?:introduction|keywords|\d+\.\s+\w+)",
            r"(?i)abstract[\s]*\n([^\n]+(?:\n[^\n]+)*?)\n[\s]*\n",
            r"(?i)abstract[\s]*([^\n]+(?:\n[^\n]+)*?)\n[\s]*(?:introduction|keywords|\d+\.\s+\w+)"
        ]
        
        for pattern in abstract_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _extract_doi(self, doc) -> str:
        """Extract DOI from a PDF document"""
        # Get text from the first few pages
        text = ""
        for i in range(min(2, len(doc))):
            text += doc[i].get_text("text")
        
        # Look for DOI patterns
        doi_patterns = [
            r"(?i)doi:\s*(10\.\d+/[^\s]+)",
            r"(?i)https?://doi\.org/(10\.\d+/[^\s]+)",
            r"(?i)(10\.\d+/[^\s]+)"
        ]
        
        for pattern in doi_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _extract_publication_date(self, doc) -> str:
        """Extract publication date from a PDF document"""
        # Get text from the first few pages
        text = ""
        for i in range(min(2, len(doc))):
            text += doc[i].get_text("text")
        
        # Look for date patterns
        date_patterns = [
            r"(?i)(?:published|received|accepted)\s+(?:on\s+)?([A-Za-z]+\s+\d{1,2},?\s+\d{4})",
            r"(?i)(?:©|copyright)\s+(?:\d{4})",
            r"(?i)(\d{4})"
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _extract_journal(self, doc) -> str:
        """Extract journal name from a PDF document"""
        # Get text from the first page
        text = doc[0].get_text("text")
        
        # Look for journal patterns
        journal_patterns = [
            r"(?i)([A-Za-z\s&]+Journal[A-Za-z\s&]+)",
            r"(?i)([A-Za-z\s&]+Transactions[A-Za-z\s&]+)",
            r"(?i)([A-Za-z\s&]+Conference[A-Za-z\s&]+)"
        ]
        
        for pattern in journal_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _extract_pdf_content(self, doc) -> str:
        """Extract the full text content from a PDF document"""
        content = ""
        
        # Extract text from each page
        for page in doc:
            content += page.get_text("text")
        
        return content
    
    def _extract_pdf_sections(self, doc) -> List[Dict[str, Any]]:
        """Extract sections from a PDF document"""
        # Get the full text content
        content = self._extract_pdf_content(doc)
        
        # Split the content into lines
        lines = content.split("\n")
        
        # Define patterns for section headers
        section_patterns = [
            r"^\s*\d+\.\s+([A-Z][A-Za-z\s]+)\s*$",  # Numbered sections: "1. Introduction"
            r"^\s*([A-Z][A-Z\s]+)\s*$",  # All caps sections: "INTRODUCTION"
            r"^\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*$"  # Title case sections: "Introduction"
        ]
        
        # Find potential section headers
        sections = []
        current_section = None
        current_content = []
        
        for line in lines:
            is_section_header = False
            
            for pattern in section_patterns:
                match = re.match(pattern, line)
                if match:
                    # Found a new section header
                    section_name = match.group(1).strip()
                    
                    # Skip if it's too short (likely a false positive)
                    if len(section_name) < 3:
                        continue
                    
                    # Skip if it's a page number or other common false positives
                    if section_name.isdigit() or section_name in ["Page", "Figure", "Table"]:
                        continue
                    
                    is_section_header = True
                    
                    # Save the previous section if it exists
                    if current_section and current_content:
                        sections.append({
                            "name": current_section,
                            "content": "\n".join(current_content).strip()
                        })
                    
                    # Start a new section
                    current_section = section_name
                    current_content = []
                    break
            
            if not is_section_header and current_section is not None:
                current_content.append(line)
        
        # Add the last section
        if current_section and current_content:
            sections.append({
                "name": current_section,
                "content": "\n".join(current_content).strip()
            })
        
        return sections
    
    def _extract_pdf_figures_tables(self, doc) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Extract figures and tables from a PDF document"""
        figures = []
        tables = []
        
        # Get the full text content
        content = self._extract_pdf_content(doc)
        
        # Extract figures
        figure_patterns = [
            r"(?i)Fig(?:ure)?\s+(\d+)[^\n]*\n([^\n]+)",
            r"(?i)Fig(?:ure)?\s+(\d+)[^\n]*:([^\n]+)"
        ]
        
        for pattern in figure_patterns:
            for match in re.finditer(pattern, content):
                figure_num = match.group(1)
                figure_caption = match.group(2).strip()
                
                figures.append({
                    "id": f"figure_{figure_num}",
                    "number": figure_num,
                    "caption": figure_caption,
                    "content": None  # We don't extract the actual figure content here
                })
        
        # Extract tables
        table_patterns = [
            r"(?i)Table\s+(\d+)[^\n]*\n([^\n]+)",
            r"(?i)Table\s+(\d+)[^\n]*:([^\n]+)"
        ]
        
        for pattern in table_patterns:
            for match in re.finditer(pattern, content):
                table_num = match.group(1)
                table_caption = match.group(2).strip()
                
                tables.append({
                    "id": f"table_{table_num}",
                    "number": table_num,
                    "caption": table_caption,
                    "content": None  # We don't extract the actual table content here
                })
        
        return figures, tables
    
    def _extract_pdf_references(self, doc) -> List[Dict[str, Any]]:
        """Extract references from a PDF document"""
        # Get the full text content
        content = self._extract_pdf_content(doc)
        
        # Find the references section
        references_section = ""
        references_patterns = [
            r"(?i)\n\s*References\s*\n([^\n]+(?:\n[^\n]+)*)",
            r"(?i)\n\s*Bibliography\s*\n([^\n]+(?:\n[^\n]+)*)",
            r"(?i)\n\s*References\s*([^\n]+(?:\n[^\n]+)*)"
        ]
        
        for pattern in references_patterns:
            match = re.search(pattern, content)
            if match:
                references_section = match.group(1)
                break
        
        if not references_section:
            return []
        
        # Split the references section into individual references
        references = []
        
        # Look for numbered references: [1], [2], etc.
        numbered_refs = re.findall(r"\[(\d+)\]([^\[]+)", references_section)
        if numbered_refs:
            for ref_num, ref_text in numbered_refs:
                references.append({
                    "id": f"ref_{ref_num}",
                    "number": ref_num,
                    "text": ref_text.strip()
                })
        else:
            # Try to split by lines that start with a number
            lines = references_section.split("\n")
            current_ref = None
            current_text = []
            
            for line in lines:
                if re.match(r"^\s*\d+\.\s+", line):
                    # New reference found
                    if current_ref is not None and current_text:
                        references.append({
                            "id": f"ref_{current_ref}",
                            "number": current_ref,
                            "text": "\n".join(current_text).strip()
                        })
                    
                    # Extract the reference number
                    match = re.match(r"^\s*(\d+)\.\s+", line)
                    current_ref = match.group(1)
                    current_text = [re.sub(r"^\s*\d+\.\s+", "", line)]
                elif current_ref is not None:
                    current_text.append(line)
            
            # Add the last reference
            if current_ref is not None and current_text:
                references.append({
                    "id": f"ref_{current_ref}",
                    "number": current_ref,
                    "text": "\n".join(current_text).strip()
                })
        
        return references
    
    async def fetch_from_arxiv(self, arxiv_id: str) -> Dict[str, Any]:
        """Fetch a paper from arXiv by ID"""
        try:
            # Clean the arXiv ID
            arxiv_id = arxiv_id.strip()
            
            # Remove the 'arXiv:' prefix if present
            if arxiv_id.startswith("arXiv:"):
                arxiv_id = arxiv_id[6:]
            
            # Construct the API URL
            url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}"
            
            # Make the request
            response = requests.get(url)
            response.raise_for_status()
            
            # Parse the XML response
            # For simplicity, we'll use regex to extract the information
            # In a production environment, you should use a proper XML parser
            
            xml = response.text
            
            # Extract the title
            title_match = re.search(r"<title>([^<]+)</title>", xml)
            title = title_match.group(1).strip() if title_match else ""
            
            # Extract the abstract
            abstract_match = re.search(r"<summary>([^<]+)</summary>", xml)
            abstract = abstract_match.group(1).strip() if abstract_match else ""
            
            # Extract the authors
            authors = []
            for author_match in re.finditer(r"<author>\s*<name>([^<]+)</name>", xml):
                authors.append(author_match.group(1).strip())
            
            # Extract the publication date
            date_match = re.search(r"<published>([^<]+)</published>", xml)
            publication_date = date_match.group(1).strip() if date_match else ""
            
            # Extract the DOI if available
            doi_match = re.search(r"<arxiv:doi>([^<]+)</arxiv:doi>", xml)
            doi = doi_match.group(1).strip() if doi_match else ""
            
            # Extract the PDF URL
            pdf_url_match = re.search(r"<link[^>]*title="PDF"[^>]*href="([^"]+)"", xml)
            pdf_url = pdf_url_match.group(1).strip() if pdf_url_match else ""
            
            # Create a unique ID for the paper
            paper_id = str(uuid.uuid4())
            
            # Create the paper object
            paper = {
                "id": paper_id,
                "source": "arxiv",
                "source_id": arxiv_id,
                "title": title,
                "authors": authors,
                "abstract": abstract,
                "publication_date": publication_date,
                "journal": "arXiv",
                "doi": doi,
                "url": pdf_url,
                "full_text": "",  # We don't fetch the full text here
                "sections": [],
                "figures": [],
                "tables": [],
                "references": [],
                "processed_at": datetime.now().isoformat()
            }
            
            return paper
            
        except Exception as e:
            logger.error(f"Error fetching paper from arXiv {arxiv_id}: {str(e)}")
            raise
    
    async def fetch_from_semantic_scholar(self, paper_id: str) -> Dict[str, Any]:
        """Fetch a paper from Semantic Scholar by ID (DOI, arXiv, etc.)"""
        try:
            # Determine the ID type
            id_type = "DOI" if paper_id.startswith("10.") else "ARXIV" if re.match(r"\d+\.\d+", paper_id) else "PAPER_ID"
            
            # Construct the API URL
            if id_type == "DOI":
                url = f"https://api.semanticscholar.org/v1/paper/{quote(paper_id)}"
            elif id_type == "ARXIV":
                url = f"https://api.semanticscholar.org/v1/paper/arXiv:{quote(paper_id)}"
            else:
                url = f"https://api.semanticscholar.org/v1/paper/{quote(paper_id)}"
            
            # Make the request
            response = requests.get(url)
            response.raise_for_status()
            
            # Parse the JSON response
            data = response.json()
            
            # Extract the information
            title = data.get("title", "")
            abstract = data.get("abstract", "")
            authors = [author.get("name", "") for author in data.get("authors", [])]
            publication_date = data.get("year", "")
            journal = data.get("venue", "")
            doi = data.get("doi", "")
            url = data.get("url", "")
            
            # Extract references
            references = []
            for i, ref in enumerate(data.get("references", [])):
                ref_title = ref.get("title", "")
                ref_authors = [author.get("name", "") for author in ref.get("authors", [])]
                ref_year = ref.get("year", "")
                
                references.append({
                    "id": f"ref_{i+1}",
                    "number": str(i+1),
                    "text": f"{', '.join(ref_authors)}. {ref_title}. {ref_year}."
                })
            
            # Create a unique ID for the paper
            paper_id = str(uuid.uuid4())
            
            # Create the paper object
            paper = {
                "id": paper_id,
                "source": "semantic_scholar",
                "source_id": data.get("paperId", ""),
                "title": title,
                "authors": authors,
                "abstract": abstract,
                "publication_date": str(publication_date),
                "journal": journal,
                "doi": doi,
                "url": url,
                "full_text": "",  # We don't fetch the full text here
                "sections": [],
                "figures": [],
                "tables": [],
                "references": references,
                "processed_at": datetime.now().isoformat()
            }
            
            return paper
            
        except Exception as e:
            logger.error(f"Error fetching paper from Semantic Scholar {paper_id}: {str(e)}")
            raise
    
    async def fetch_from_pubmed(self, pubmed_id: str) -> Dict[str, Any]:
        """Fetch a paper from PubMed by ID"""
        try:
            # Clean the PubMed ID
            pubmed_id = pubmed_id.strip()
            
            # Construct the API URL
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pubmed_id}&retmode=xml"
            
            # Make the request
            response = requests.get(url)
            response.raise_for_status()
            
            # Parse the XML response
            # For simplicity, we'll use regex to extract the information
            # In a production environment, you should use a proper XML parser
            
            xml = response.text
            
            # Extract the title
            title_match = re.search(r"<ArticleTitle>([^<]+)</ArticleTitle>", xml)
            title = title_match.group(1).strip() if title_match else ""
            
            # Extract the abstract
            abstract_match = re.search(r"<AbstractText>([^<]+)</AbstractText>", xml)
            abstract = abstract_match.group(1).strip() if abstract_match else ""
            
            # Extract the authors
            authors = []
            for author_match in re.finditer(r"<Author[^>]*>\s*<LastName>([^<]+)</LastName>\s*<ForeName>([^<]+)</ForeName>", xml):
                last_name = author_match.group(1).strip()
                fore_name = author_match.group(2).strip()
                authors.append(f"{fore_name} {last_name}")
            
            # Extract the publication date
            year_match = re.search(r"<Year>([^<]+)</Year>", xml)
            month_match = re.search(r"<Month>([^<]+)</Month>", xml)
            day_match = re.search(r"<Day>([^<]+)</Day>", xml)
            
            year = year_match.group(1).strip() if year_match else ""
            month = month_match.group(1).strip() if month_match else ""
            day = day_match.group(1).strip() if day_match else ""
            
            publication_date = ""
            if year:
                publication_date = year
                if month:
                    publication_date = f"{month} {publication_date}"
                    if day:
                        publication_date = f"{day} {publication_date}"
            
            # Extract the journal
            journal_match = re.search(r"<Title>([^<]+)</Title>", xml)
            journal = journal_match.group(1).strip() if journal_match else ""
            
            # Extract the DOI if available
            doi_match = re.search(r"<ArticleId IdType="doi">([^<]+)</ArticleId>", xml)
            doi = doi_match.group(1).strip() if doi_match else ""
            
            # Create a unique ID for the paper
            paper_id = str(uuid.uuid4())
            
            # Create the paper object
            paper = {
                "id": paper_id,
                "source": "pubmed",
                "source_id": pubmed_id,
                "title": title,
                "authors": authors,
                "abstract": abstract,
                "publication_date": publication_date,
                "journal": journal,
                "doi": doi,
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pubmed_id}/",
                "full_text": "",  # We don't fetch the full text here
                "sections": [],
                "figures": [],
                "tables": [],
                "references": [],
                "processed_at": datetime.now().isoformat()
            }
            
            return paper
            
        except Exception as e:
            logger.error(f"Error fetching paper from PubMed {pubmed_id}: {str(e)}")
            raise
    
    async def search_arxiv(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search for papers on arXiv"""
        try:
            # Encode the query
            encoded_query = quote(query)
            
            # Construct the API URL
            url = f"http://export.arxiv.org/api/query?search_query=all:{encoded_query}&start=0&max_results={max_results}"
            
            # Make the request
            response = requests.get(url)
            response.raise_for_status()
            
            # Parse the XML response
            xml = response.text
            
            # Extract the entries
            entries = re.findall(r"<entry>(.+?)</entry>", xml, re.DOTALL)
            
            results = []
            
            for entry in entries:
                # Extract the ID
                id_match = re.search(r"<id>http://arxiv\.org/abs/([^<]+)</id>", entry)
                arxiv_id = id_match.group(1).strip() if id_match else ""
                
                # Extract the title
                title_match = re.search(r"<title>([^<]+)</title>", entry)
                title = title_match.group(1).strip() if title_match else ""
                
                # Extract the abstract
                abstract_match = re.search(r"<summary>([^<]+)</summary>", entry)
                abstract = abstract_match.group(1).strip() if abstract_match else ""
                
                # Extract the authors
                authors = []
                for author_match in re.finditer(r"<author>\s*<name>([^<]+)</name>", entry):
                    authors.append(author_match.group(1).strip())
                
                # Extract the publication date
                date_match = re.search(r"<published>([^<]+)</published>", entry)
                publication_date = date_match.group(1).strip() if date_match else ""
                
                # Extract the categories
                categories = []
                for category_match in re.finditer(r"<category[^>]*term="([^"]+)"", entry):
                    categories.append(category_match.group(1).strip())
                
                # Create a result object
                result = {
                    "id": arxiv_id,
                    "title": title,
                    "authors": authors,
                    "abstract": abstract,
                    "publication_date": publication_date,
                    "categories": categories,
                    "source": "arxiv",
                    "url": f"https://arxiv.org/abs/{arxiv_id}",
                    "pdf_url": f"https://arxiv.org/pdf/{arxiv_id}.pdf"
                }
                
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching arXiv for {query}: {str(e)}")
            raise
    
    async def search_semantic_scholar(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search for papers on Semantic Scholar"""
        try:
            # Encode the query
            encoded_query = quote(query)
            
            # Construct the API URL
            url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={encoded_query}&limit={max_results}&fields=title,abstract,authors,year,venue,url,externalIds"
            
            # Make the request
            response = requests.get(url)
            response.raise_for_status()
            
            # Parse the JSON response
            data = response.json()
            
            results = []
            
            for paper in data.get("data", []):
                # Extract the information
                paper_id = paper.get("paperId", "")
                title = paper.get("title", "")
                abstract = paper.get("abstract", "")
                authors = [author.get("name", "") for author in paper.get("authors", [])]
                year = paper.get("year", "")
                venue = paper.get("venue", "")
                url = paper.get("url", "")
                
                # Extract external IDs
                external_ids = paper.get("externalIds", {})
                doi = external_ids.get("DOI", "")
                arxiv_id = external_ids.get("ARXIV", "")
                
                # Create a result object
                result = {
                    "id": paper_id,
                    "title": title,
                    "authors": authors,
                    "abstract": abstract,
                    "publication_date": str(year),
                    "journal": venue,
                    "doi": doi,
                    "arxiv_id": arxiv_id,
                    "source": "semantic_scholar",
                    "url": url
                }
                
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching Semantic Scholar for {query}: {str(e)}")
            raise
    
    async def search_pubmed(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search for papers on PubMed"""
        try:
            # Encode the query
            encoded_query = quote(query)
            
            # Construct the API URL for search
            search_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={encoded_query}&retmax={max_results}&retmode=json"
            
            # Make the search request
            search_response = requests.get(search_url)
            search_response.raise_for_status()
            
            # Parse the JSON response
            search_data = search_response.json()
            
            # Extract the IDs
            ids = search_data.get("esearchresult", {}).get("idlist", [])
            
            if not ids:
                return []
            
            # Construct the API URL for fetching the details
            fetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={','.join(ids)}&retmode=json"
            
            # Make the fetch request
            fetch_response = requests.get(fetch_url)
            fetch_response.raise_for_status()
            
            # Parse the JSON response
            fetch_data = fetch_response.json()
            
            results = []
            
            for pubmed_id in ids:
                # Extract the paper data
                paper_data = fetch_data.get("result", {}).get(pubmed_id, {})
                
                if not paper_data:
                    continue
                
                # Extract the information
                title = paper_data.get("title", "")
                abstract = ""  # Abstract is not included in the summary
                authors = [author.get("name", "") for author in paper_data.get("authors", [])]
                publication_date = paper_data.get("pubdate", "")
                journal = paper_data.get("source", "")
                doi = ""  # DOI is not included in the summary
                
                # Create a result object
                result = {
                    "id": pubmed_id,
                    "title": title,
                    "authors": authors,
                    "abstract": abstract,
                    "publication_date": publication_date,
                    "journal": journal,
                    "doi": doi,
                    "source": "pubmed",
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pubmed_id}/"
                }
                
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching PubMed for {query}: {str(e)}")
            raise