import React, { useState } from 'react';
import './Search.css';

function Search() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchSource, setSearchSource] = useState('all');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [activeFilters, setActiveFilters] = useState({
    year: 'all',
    type: 'all',
    sortBy: 'relevance'
  });

  // Mock search results
  const mockResults = [
    {
      id: 1,
      title: 'Attention Is All You Need',
      authors: 'Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin',
      abstract: 'The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely...',
      year: 2017,
      source: 'arxiv',
      citations: 52000,
      type: 'research',
      url: 'https://arxiv.org/abs/1706.03762'
    },
    {
      id: 2,
      title: 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
      authors: 'Jacob Devlin, Ming-Wei Chang, Kenton Lee, Kristina Toutanova',
      abstract: 'We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers. Unlike recent language representation models, BERT is designed to pre-train deep bidirectional representations from unlabeled text by jointly conditioning on both left and right context in all layers...',
      year: 2018,
      source: 'arxiv',
      citations: 48000,
      type: 'research',
      url: 'https://arxiv.org/abs/1810.04805'
    },
    {
      id: 3,
      title: 'Language Models are Few-Shot Learners',
      authors: 'Tom B. Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah, Jared Kaplan, Prafulla Dhariwal, Arvind Neelakantan, Pranav Shyam, Girish Sastry, Amanda Askell, et al.',
      abstract: 'Recent work has demonstrated substantial gains on many NLP tasks and benchmarks by pre-training on a large corpus of text followed by fine-tuning on a specific task. While typically task-agnostic in architecture, this method still requires task-specific fine-tuning datasets of thousands or tens of thousands of examples. By contrast, humans can generally perform a new language task from only a few examples or from simple instructions...',
      year: 2020,
      source: 'arxiv',
      citations: 15000,
      type: 'research',
      url: 'https://arxiv.org/abs/2005.14165'
    },
  ];

  const handleSearch = (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    
    setIsSearching(true);
    
    // Simulate API call delay
    setTimeout(() => {
      setSearchResults(mockResults);
      setIsSearching(false);
    }, 1000);
  };

  const handleFilterChange = (filterType, value) => {
    setActiveFilters(prev => ({
      ...prev,
      [filterType]: value
    }));
  };

  return (
    <div className="search-section">
      <h1>Search Research Papers</h1>
      
      <div className="search-container">
        <form onSubmit={handleSearch} className="search-form">
          <div className="search-input-container">
            <input
              type="text"
              className="search-input"
              placeholder="Search for papers, authors, topics..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <button type="submit" className="search-button" disabled={isSearching}>
              {isSearching ? 'Searching...' : 'Search'}
            </button>
          </div>
          
          <div className="search-options">
            <div className="source-selector">
              <label>Source:</label>
              <select 
                value={searchSource} 
                onChange={(e) => setSearchSource(e.target.value)}
              >
                <option value="all">All Sources</option>
                <option value="arxiv">arXiv</option>
                <option value="pubmed">PubMed Central</option>
                <option value="semantic">Semantic Scholar</option>
                <option value="core">CORE</option>
                <option value="crossref">CrossRef</option>
                <option value="biorxiv">bioRxiv/medRxiv</option>
                <option value="paperswithcode">Papers with Code</option>
              </select>
            </div>
          </div>
        </form>
      </div>
      
      {searchResults.length > 0 && (
        <div className="search-results-container">
          <div className="results-header">
            <h2>Search Results</h2>
            <div className="results-count">{searchResults.length} papers found</div>
          </div>
          
          <div className="filters-container">
            <div className="filter-group">
              <label>Year:</label>
              <select 
                value={activeFilters.year} 
                onChange={(e) => handleFilterChange('year', e.target.value)}
              >
                <option value="all">All Years</option>
                <option value="2023">2023</option>
                <option value="2022">2022</option>
                <option value="2021">2021</option>
                <option value="2020">2020</option>
                <option value="2019">2019</option>
                <option value="2018">2018</option>
                <option value="2017">2017</option>
              </select>
            </div>
            
            <div className="filter-group">
              <label>Type:</label>
              <select 
                value={activeFilters.type} 
                onChange={(e) => handleFilterChange('type', e.target.value)}
              >
                <option value="all">All Types</option>
                <option value="research">Research Paper</option>
                <option value="review">Review</option>
                <option value="preprint">Preprint</option>
                <option value="conference">Conference Paper</option>
              </select>
            </div>
            
            <div className="filter-group">
              <label>Sort By:</label>
              <select 
                value={activeFilters.sortBy} 
                onChange={(e) => handleFilterChange('sortBy', e.target.value)}
              >
                <option value="relevance">Relevance</option>
                <option value="date-newest">Date (Newest)</option>
                <option value="date-oldest">Date (Oldest)</option>
                <option value="citations">Citations</option>
              </select>
            </div>
          </div>
          
          <div className="search-results">
            {searchResults.map(paper => (
              <div className="result-card" key={paper.id}>
                <h3 className="paper-title">
                  <a href={paper.url} target="_blank" rel="noopener noreferrer">
                    {paper.title}
                  </a>
                </h3>
                <div className="paper-meta">
                  <span className="paper-authors">{paper.authors}</span>
                  <div className="paper-details">
                    <span className="paper-year">{paper.year}</span>
                    <span className="paper-source">{paper.source}</span>
                    <span className="paper-citations">Citations: {paper.citations.toLocaleString()}</span>
                  </div>
                </div>
                <p className="paper-abstract">{paper.abstract}</p>
                <div className="paper-actions">
                  <button className="btn btn-outline">Add to Library</button>
                  <button className="btn btn-outline">Analyze</button>
                  <button className="btn btn-primary">View Full Paper</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {searchQuery && searchResults.length === 0 && !isSearching && (
        <div className="no-results">
          <h2>No results found</h2>
          <p>Try adjusting your search terms or filters</p>
        </div>
      )}
      
      {!searchQuery && searchResults.length === 0 && (
        <div className="search-tips">
          <h2>Search Tips</h2>
          <ul>
            <li>Use specific keywords related to your research interest</li>
            <li>Include author names for targeted results</li>
            <li>Try searching for paper titles if you know them</li>
            <li>Use quotes for exact phrase matching</li>
            <li>Combine keywords with Boolean operators (AND, OR, NOT)</li>
          </ul>
          <div className="popular-searches">
            <h3>Popular Searches</h3>
            <div className="search-tags">
              <button className="search-tag" onClick={() => setSearchQuery('transformer neural networks')}>transformer neural networks</button>
              <button className="search-tag" onClick={() => setSearchQuery('large language models')}>large language models</button>
              <button className="search-tag" onClick={() => setSearchQuery('reinforcement learning')}>reinforcement learning</button>
              <button className="search-tag" onClick={() => setSearchQuery('computer vision')}>computer vision</button>
              <button className="search-tag" onClick={() => setSearchQuery('graph neural networks')}>graph neural networks</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Search;