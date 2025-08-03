import React, { useState } from 'react';
import './Papers.css';

function Papers() {
  const [activeTab, setActiveTab] = useState('search');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchSource, setSearchSource] = useState('all');
  
  const papers = [
    {
      id: 1,
      title: 'Attention Is All You Need',
      authors: ['Ashish Vaswani', 'Noam Shazeer', 'Niki Parmar'],
      abstract: 'The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely...',
      source: 'arxiv',
      date: '2017-06-12',
      url: 'https://arxiv.org/abs/1706.03762',
    },
    {
      id: 2,
      title: 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
      authors: ['Jacob Devlin', 'Ming-Wei Chang', 'Kenton Lee', 'Kristina Toutanova'],
      abstract: 'We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers. Unlike recent language representation models, BERT is designed to pre-train deep bidirectional representations from unlabeled text by jointly conditioning on both left and right context in all layers...',
      source: 'arxiv',
      date: '2018-10-11',
      url: 'https://arxiv.org/abs/1810.04805',
    },
    {
      id: 3,
      title: 'GPT-4 Technical Report',
      authors: ['OpenAI'],
      abstract: 'We report the development of GPT-4, a large-scale, multimodal model which can accept image and text inputs and produce text outputs. While less capable than humans in many real-world scenarios, GPT-4 exhibits human-level performance on various professional and academic benchmarks...',
      source: 'arxiv',
      date: '2023-03-27',
      url: 'https://arxiv.org/abs/2303.08774',
    },
  ];

  const renderTab = () => {
    switch (activeTab) {
      case 'search':
        return (
          <div className="papers-search">
            <div className="search-controls">
              <div className="search-input-container">
                <input
                  type="text"
                  placeholder="Search papers by title, author, or keyword"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="search-input"
                />
                <button className="search-button">Search</button>
              </div>
              <div className="search-filters">
                <select 
                  value={searchSource} 
                  onChange={(e) => setSearchSource(e.target.value)}
                  className="source-select"
                >
                  <option value="all">All Sources</option>
                  <option value="arxiv">ArXiv</option>
                  <option value="pubmed">PubMed</option>
                  <option value="semantic_scholar">Semantic Scholar</option>
                </select>
              </div>
            </div>
            
            <div className="papers-list">
              {papers.map(paper => (
                <div className="paper-card" key={paper.id}>
                  <h3 className="paper-title">{paper.title}</h3>
                  <div className="paper-meta">
                    <span className="paper-authors">{paper.authors.join(', ')}</span>
                    <span className="paper-date">{paper.date}</span>
                    <span className="paper-source">{paper.source}</span>
                  </div>
                  <p className="paper-abstract">{paper.abstract}</p>
                  <div className="paper-actions">
                    <button className="btn btn-outline">View Details</button>
                    <button className="btn btn-primary">Analyze</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );
      case 'upload':
        return (
          <div className="papers-upload">
            <div className="upload-container">
              <div className="upload-area">
                <div className="upload-icon">📄</div>
                <h3>Upload Research Paper</h3>
                <p>Drag and drop a PDF file here, or click to select a file</p>
                <input type="file" id="file-upload" className="file-input" />
                <label htmlFor="file-upload" className="btn btn-primary">Select File</label>
              </div>
            </div>
          </div>
        );
      case 'my-papers':
        return (
          <div className="my-papers">
            <h2>My Papers</h2>
            <div className="papers-list">
              {papers.map(paper => (
                <div className="paper-card" key={paper.id}>
                  <h3 className="paper-title">{paper.title}</h3>
                  <div className="paper-meta">
                    <span className="paper-authors">{paper.authors.join(', ')}</span>
                    <span className="paper-date">{paper.date}</span>
                    <span className="paper-source">{paper.source}</span>
                  </div>
                  <p className="paper-abstract">{paper.abstract}</p>
                  <div className="paper-actions">
                    <button className="btn btn-outline">View Details</button>
                    <button className="btn btn-outline">Delete</button>
                    <button className="btn btn-primary">Analyze</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="papers-section">
      <h1>Research Papers</h1>
      
      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'search' ? 'active' : ''}`}
          onClick={() => setActiveTab('search')}
        >
          Search Papers
        </button>
        <button 
          className={`tab ${activeTab === 'upload' ? 'active' : ''}`}
          onClick={() => setActiveTab('upload')}
        >
          Upload Paper
        </button>
        <button 
          className={`tab ${activeTab === 'my-papers' ? 'active' : ''}`}
          onClick={() => setActiveTab('my-papers')}
        >
          My Papers
        </button>
      </div>
      
      <div className="tab-content">
        {renderTab()}
      </div>
    </div>
  );
}

export default Papers;