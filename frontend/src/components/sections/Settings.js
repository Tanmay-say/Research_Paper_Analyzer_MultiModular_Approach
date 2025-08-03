import React, { useState } from 'react';
import './Settings.css';

function Settings() {
  const [activeTab, setActiveTab] = useState('api-keys');
  
  // Mock API key data
  const [apiKeys, setApiKeys] = useState({
    groq: { key: 'gsk_*****************************', status: 'valid' },
    openrouter: { key: 'sk-or-v1-*********************', status: 'valid' },
    nvidia: { key: 'nvapi-*************************', status: 'valid' },
    together: { key: 'tok_***************************', status: 'valid' },
    huggingface: { key: 'hf_***************************', status: 'valid' },
    replicate: { key: 'r8_***************************', status: 'valid' },
    cohere: { key: 'Co***************************', status: 'valid' },
    google: { key: '', status: 'missing' },
    tavily: { key: '', status: 'missing' },
  });
  
  // Mock database settings
  const [dbSettings, setDbSettings] = useState({
    postgres: { url: 'postgresql://username:password@localhost:5432/research_papers', status: 'connected' },
    chroma: { url: 'http://localhost:8000', status: 'connected' },
    redis: { url: 'redis://localhost:6379', status: 'connected' },
  });
  
  // Mock user preferences
  const [userPreferences, setUserPreferences] = useState({
    theme: 'light',
    defaultSearchSource: 'all',
    defaultWorkflowTemplate: 'literature-review',
    autoSaveDrafts: true,
    showTutorials: true,
  });
  
  const handleApiKeyChange = (provider, value) => {
    setApiKeys(prev => ({
      ...prev,
      [provider]: {
        ...prev[provider],
        key: value,
        status: value ? 'valid' : 'missing'
      }
    }));
  };
  
  const handleDbSettingChange = (db, value) => {
    setDbSettings(prev => ({
      ...prev,
      [db]: {
        ...prev[db],
        url: value,
        status: value ? 'connected' : 'disconnected'
      }
    }));
  };
  
  const handlePreferenceChange = (preference, value) => {
    setUserPreferences(prev => ({
      ...prev,
      [preference]: value
    }));
  };
  
  const renderTab = () => {
    switch (activeTab) {
      case 'api-keys':
        return (
          <div className="api-keys-settings">
            <h2>API Keys</h2>
            <p className="settings-description">
              Configure your API keys for various providers. These keys are required for the platform to access AI models.
              All keys are stored securely and never shared.
            </p>
            
            <div className="settings-list">
              {Object.entries(apiKeys).map(([provider, data]) => (
                <div className="setting-item" key={provider}>
                  <div className="setting-header">
                    <label className="setting-label" htmlFor={`api-${provider}`}>
                      {provider.charAt(0).toUpperCase() + provider.slice(1)} API Key
                    </label>
                    <span className={`status-badge ${data.status}`}>
                      {data.status === 'valid' ? 'Valid' : 'Missing'}
                    </span>
                  </div>
                  <div className="setting-input-group">
                    <input
                      type="password"
                      id={`api-${provider}`}
                      className="setting-input"
                      value={data.key}
                      onChange={(e) => handleApiKeyChange(provider, e.target.value)}
                      placeholder={`Enter your ${provider} API key`}
                    />
                    <button className="input-action-btn">
                      <span className="icon">👁️</span>
                    </button>
                  </div>
                  <div className="setting-help">
                    Get your API key from the {provider.charAt(0).toUpperCase() + provider.slice(1)} developer portal
                  </div>
                </div>
              ))}
            </div>
            
            <div className="settings-actions">
              <button className="btn btn-outline">Reset</button>
              <button className="btn btn-primary">Save Changes</button>
            </div>
          </div>
        );
      case 'database':
        return (
          <div className="database-settings">
            <h2>Database Configuration</h2>
            <p className="settings-description">
              Configure your database connections for storing papers, embeddings, and cache data.
            </p>
            
            <div className="settings-list">
              {Object.entries(dbSettings).map(([db, data]) => (
                <div className="setting-item" key={db}>
                  <div className="setting-header">
                    <label className="setting-label" htmlFor={`db-${db}`}>
                      {db.charAt(0).toUpperCase() + db.slice(1)} Connection URL
                    </label>
                    <span className={`status-badge ${data.status}`}>
                      {data.status}
                    </span>
                  </div>
                  <input
                    type="text"
                    id={`db-${db}`}
                    className="setting-input"
                    value={data.url}
                    onChange={(e) => handleDbSettingChange(db, e.target.value)}
                    placeholder={`Enter your ${db} connection URL`}
                  />
                  <div className="setting-help">
                    {db === 'postgres' && 'PostgreSQL database for storing paper metadata and user data'}
                    {db === 'chroma' && 'ChromaDB for storing vector embeddings for semantic search'}
                    {db === 'redis' && 'Redis for caching and background job processing'}
                  </div>
                </div>
              ))}
            </div>
            
            <div className="database-actions">
              <button className="btn btn-outline">Test Connections</button>
              <button className="btn btn-primary">Save Changes</button>
            </div>
          </div>
        );
      case 'preferences':
        return (
          <div className="user-preferences">
            <h2>User Preferences</h2>
            <p className="settings-description">
              Customize your experience with the Research Paper Analysis Platform.
            </p>
            
            <div className="settings-list">
              <div className="setting-item">
                <label className="setting-label">Theme</label>
                <div className="radio-group">
                  <div className="radio-item">
                    <input
                      type="radio"
                      id="theme-light"
                      name="theme"
                      checked={userPreferences.theme === 'light'}
                      onChange={() => handlePreferenceChange('theme', 'light')}
                    />
                    <label htmlFor="theme-light">Light</label>
                  </div>
                  <div className="radio-item">
                    <input
                      type="radio"
                      id="theme-dark"
                      name="theme"
                      checked={userPreferences.theme === 'dark'}
                      onChange={() => handlePreferenceChange('theme', 'dark')}
                    />
                    <label htmlFor="theme-dark">Dark</label>
                  </div>
                  <div className="radio-item">
                    <input
                      type="radio"
                      id="theme-system"
                      name="theme"
                      checked={userPreferences.theme === 'system'}
                      onChange={() => handlePreferenceChange('theme', 'system')}
                    />
                    <label htmlFor="theme-system">System</label>
                  </div>
                </div>
              </div>
              
              <div className="setting-item">
                <label className="setting-label" htmlFor="default-search-source">Default Search Source</label>
                <select
                  id="default-search-source"
                  className="setting-select"
                  value={userPreferences.defaultSearchSource}
                  onChange={(e) => handlePreferenceChange('defaultSearchSource', e.target.value)}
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
              
              <div className="setting-item">
                <label className="setting-label" htmlFor="default-workflow">Default Workflow Template</label>
                <select
                  id="default-workflow"
                  className="setting-select"
                  value={userPreferences.defaultWorkflowTemplate}
                  onChange={(e) => handlePreferenceChange('defaultWorkflowTemplate', e.target.value)}
                >
                  <option value="literature-review">Literature Review Pipeline</option>
                  <option value="paper-deep-dive">Paper Deep Dive</option>
                  <option value="quick-summary">Quick Summary</option>
                </select>
              </div>
              
              <div className="setting-item">
                <div className="setting-switch">
                  <label className="setting-label" htmlFor="auto-save">Auto-save Drafts</label>
                  <div className="toggle-switch">
                    <input
                      type="checkbox"
                      id="auto-save"
                      className="toggle-input"
                      checked={userPreferences.autoSaveDrafts}
                      onChange={(e) => handlePreferenceChange('autoSaveDrafts', e.target.checked)}
                    />
                    <label htmlFor="auto-save" className="toggle-label"></label>
                  </div>
                </div>
                <div className="setting-help">Automatically save your work in progress</div>
              </div>
              
              <div className="setting-item">
                <div className="setting-switch">
                  <label className="setting-label" htmlFor="show-tutorials">Show Tutorials</label>
                  <div className="toggle-switch">
                    <input
                      type="checkbox"
                      id="show-tutorials"
                      className="toggle-input"
                      checked={userPreferences.showTutorials}
                      onChange={(e) => handlePreferenceChange('showTutorials', e.target.checked)}
                    />
                    <label htmlFor="show-tutorials" className="toggle-label"></label>
                  </div>
                </div>
                <div className="setting-help">Show tutorial tooltips and guides</div>
              </div>
            </div>
            
            <div className="settings-actions">
              <button className="btn btn-outline">Reset to Defaults</button>
              <button className="btn btn-primary">Save Preferences</button>
            </div>
          </div>
        );
      case 'about':
        return (
          <div className="about-section">
            <h2>About the Platform</h2>
            
            <div className="about-content">
              <div className="platform-info">
                <h3>Research Paper Analysis Platform</h3>
                <p className="version">Version 0.1.0 (Alpha)</p>
                <p className="description">
                  A visual flow-based research paper analysis platform that leverages free AI APIs and open-source models
                  to help researchers analyze, summarize, and extract insights from scientific papers.
                </p>
              </div>
              
              <div className="features-list">
                <h3>Key Features</h3>
                <ul>
                  <li>Multi-agent system with specialized AI agents for different tasks</li>
                  <li>Smart routing between free API providers</li>
                  <li>Visual workflow builder for customized paper analysis pipelines</li>
                  <li>Integration with multiple free paper sources</li>
                  <li>Advanced caching and optimization for free API usage</li>
                </ul>
              </div>
              
              <div className="credits">
                <h3>Credits</h3>
                <p>Developed as an open-source project.</p>
                <p>Powered by:</p>
                <ul className="providers-list">
                  <li>Groq</li>
                  <li>OpenRouter</li>
                  <li>NVIDIA NIM</li>
                  <li>Together AI</li>
                  <li>Hugging Face</li>
                  <li>Replicate</li>
                  <li>Cohere</li>
                </ul>
              </div>
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="settings-section">
      <h1>Settings</h1>
      
      <div className="settings-container">
        <div className="settings-sidebar">
          <button 
            className={`settings-nav-item ${activeTab === 'api-keys' ? 'active' : ''}`}
            onClick={() => setActiveTab('api-keys')}
          >
            API Keys
          </button>
          <button 
            className={`settings-nav-item ${activeTab === 'database' ? 'active' : ''}`}
            onClick={() => setActiveTab('database')}
          >
            Database
          </button>
          <button 
            className={`settings-nav-item ${activeTab === 'preferences' ? 'active' : ''}`}
            onClick={() => setActiveTab('preferences')}
          >
            Preferences
          </button>
          <button 
            className={`settings-nav-item ${activeTab === 'about' ? 'active' : ''}`}
            onClick={() => setActiveTab('about')}
          >
            About
          </button>
        </div>
        
        <div className="settings-content">
          {renderTab()}
        </div>
      </div>
    </div>
  );
}

export default Settings;