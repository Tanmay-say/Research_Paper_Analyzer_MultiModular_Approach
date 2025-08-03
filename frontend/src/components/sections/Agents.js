import React, { useState } from 'react';
import './Agents.css';

function Agents() {
  const [activeTab, setActiveTab] = useState('overview');
  
  const agents = [
    {
      id: 'orchestrator',
      name: 'Orchestrator Agent',
      description: 'Coordinates the workflow between different specialized agents',
      primaryModel: 'Groq Mixtral 8x7B',
      fallbackModel: 'Together Llama 3 8B',
      status: 'active',
      usage: 78,
    },
    {
      id: 'research',
      name: 'Research & Search Agent',
      description: 'Searches and retrieves relevant papers from various sources',
      primaryModel: 'Groq Llama 3 8B',
      fallbackModel: 'Together Llama 3 8B',
      status: 'active',
      usage: 92,
    },
    {
      id: 'analysis',
      name: 'Deep Analysis Agent',
      description: 'Performs in-depth analysis of paper content and extracts key insights',
      primaryModel: 'Groq Mixtral 8x7B',
      fallbackModel: 'NVIDIA Llama 3 70B',
      status: 'active',
      usage: 65,
    },
    {
      id: 'summarization',
      name: 'Summarization Agent',
      description: 'Creates concise summaries of papers at different levels of detail',
      primaryModel: 'Groq Llama 3 8B',
      fallbackModel: 'Together Llama 3 8B',
      status: 'active',
      usage: 87,
    },
    {
      id: 'code',
      name: 'Code & LaTeX Agent',
      description: 'Extracts, explains, and generates code and LaTeX from papers',
      primaryModel: 'Groq Mixtral 8x7B',
      fallbackModel: 'NVIDIA Llama 3 70B',
      status: 'active',
      usage: 42,
    },
    {
      id: 'embedding',
      name: 'Embedding Agent',
      description: 'Creates vector embeddings of paper content for semantic search',
      primaryModel: 'Cohere Embed English v3.0',
      fallbackModel: 'HuggingFace BAAI/bge-base-en-v1.5',
      status: 'active',
      usage: 95,
    },
  ];

  const providers = [
    {
      id: 'groq',
      name: 'Groq',
      models: ['Mixtral 8x7B', 'Llama 3 8B'],
      status: 'active',
      usagePercent: 85,
      requestsPerMin: 100,
      tokensPerMin: 100000,
    },
    {
      id: 'openrouter',
      name: 'OpenRouter',
      models: ['Anthropic Claude 3 Opus'],
      status: 'active',
      usagePercent: 30,
      requestsPerMin: 10,
      tokensPerMin: 20000,
    },
    {
      id: 'nvidia',
      name: 'NVIDIA NIM',
      models: ['Llama 3 70B'],
      status: 'active',
      usagePercent: 45,
      requestsPerMin: 20,
      tokensPerMin: 40000,
    },
    {
      id: 'together',
      name: 'Together AI',
      models: ['Llama 3 8B'],
      status: 'active',
      usagePercent: 60,
      requestsPerMin: 60,
      tokensPerMin: 60000,
    },
    {
      id: 'huggingface',
      name: 'Hugging Face',
      models: ['BAAI/bge-base-en-v1.5'],
      status: 'active',
      usagePercent: 40,
      requestsPerMin: 30,
      tokensPerMin: 30000,
    },
    {
      id: 'cohere',
      name: 'Cohere',
      models: ['Embed English v3.0'],
      status: 'active',
      usagePercent: 70,
      requestsPerMin: 100,
      tokensPerMin: 100000,
    },
  ];

  const renderTab = () => {
    switch (activeTab) {
      case 'overview':
        return (
          <div className="agents-overview">
            <h2>Agent Overview</h2>
            <p className="overview-description">
              The platform uses specialized AI agents powered by free API providers to analyze research papers.
              Each agent is optimized for specific tasks in the research paper analysis workflow.
            </p>
            
            <div className="agents-list">
              {agents.map(agent => (
                <div className="agent-card" key={agent.id}>
                  <div className="agent-header">
                    <h3 className="agent-name">{agent.name}</h3>
                    <span className={`agent-status ${agent.status}`}>{agent.status}</span>
                  </div>
                  <p className="agent-description">{agent.description}</p>
                  <div className="agent-models">
                    <div className="model-item">
                      <span className="model-label">Primary:</span>
                      <span className="model-name">{agent.primaryModel}</span>
                    </div>
                    <div className="model-item">
                      <span className="model-label">Fallback:</span>
                      <span className="model-name">{agent.fallbackModel}</span>
                    </div>
                  </div>
                  <div className="agent-usage">
                    <div className="usage-bar">
                      <div 
                        className="usage-fill" 
                        style={{ width: `${agent.usage}%` }}
                      ></div>
                    </div>
                    <span className="usage-text">{agent.usage}% Usage</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );
      case 'providers':
        return (
          <div className="providers-overview">
            <h2>API Providers</h2>
            <p className="providers-description">
              The platform leverages free API tiers from various providers to power the agent system.
              Each provider has specific rate limits and model offerings.
            </p>
            
            <div className="providers-list">
              {providers.map(provider => (
                <div className="provider-card" key={provider.id}>
                  <div className="provider-header">
                    <h3 className="provider-name">{provider.name}</h3>
                    <span className={`provider-status ${provider.status}`}>{provider.status}</span>
                  </div>
                  <div className="provider-models">
                    <span className="models-label">Available Models:</span>
                    <div className="models-list">
                      {provider.models.map((model, index) => (
                        <span className="model-badge" key={index}>{model}</span>
                      ))}
                    </div>
                  </div>
                  <div className="provider-limits">
                    <div className="limit-item">
                      <span className="limit-label">Requests/min:</span>
                      <span className="limit-value">{provider.requestsPerMin}</span>
                    </div>
                    <div className="limit-item">
                      <span className="limit-label">Tokens/min:</span>
                      <span className="limit-value">{provider.tokensPerMin.toLocaleString()}</span>
                    </div>
                  </div>
                  <div className="provider-usage">
                    <div className="usage-bar">
                      <div 
                        className="usage-fill" 
                        style={{ width: `${provider.usagePercent}%` }}
                      ></div>
                    </div>
                    <span className="usage-text">{provider.usagePercent}% Usage</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );
      case 'settings':
        return (
          <div className="agent-settings">
            <h2>Agent Settings</h2>
            <p className="settings-description">
              Configure agent behavior, model preferences, and routing strategies.
            </p>
            
            <div className="settings-section">
              <h3>Smart Agent Router</h3>
              <div className="setting-group">
                <div className="setting-item">
                  <label className="setting-label">Routing Strategy</label>
                  <select className="setting-input">
                    <option value="cost">Cost Optimization</option>
                    <option value="performance">Performance Optimization</option>
                    <option value="balanced">Balanced</option>
                  </select>
                </div>
                <div className="setting-item">
                  <label className="setting-label">Fallback Chain Depth</label>
                  <select className="setting-input">
                    <option value="1">1 Level</option>
                    <option value="2">2 Levels</option>
                    <option value="3">3 Levels</option>
                  </select>
                </div>
                <div className="setting-item">
                  <label className="setting-label">Auto-retry Failed Requests</label>
                  <div className="toggle-switch">
                    <input type="checkbox" id="auto-retry" className="toggle-input" checked />
                    <label htmlFor="auto-retry" className="toggle-label"></label>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="settings-section">
              <h3>Caching Strategy</h3>
              <div className="setting-group">
                <div className="setting-item">
                  <label className="setting-label">Cache Duration (hours)</label>
                  <input type="number" className="setting-input" value="24" />
                </div>
                <div className="setting-item">
                  <label className="setting-label">Enable Smart Cache</label>
                  <div className="toggle-switch">
                    <input type="checkbox" id="smart-cache" className="toggle-input" checked />
                    <label htmlFor="smart-cache" className="toggle-label"></label>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="settings-actions">
              <button className="btn btn-outline">Reset to Defaults</button>
              <button className="btn btn-primary">Save Settings</button>
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="agents-section">
      <h1>Agents</h1>
      
      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          Agent Overview
        </button>
        <button 
          className={`tab ${activeTab === 'providers' ? 'active' : ''}`}
          onClick={() => setActiveTab('providers')}
        >
          API Providers
        </button>
        <button 
          className={`tab ${activeTab === 'settings' ? 'active' : ''}`}
          onClick={() => setActiveTab('settings')}
        >
          Settings
        </button>
      </div>
      
      <div className="tab-content">
        {renderTab()}
      </div>
    </div>
  );
}

export default Agents;