import React, { useState } from 'react';
import './Workflows.css';

function Workflows() {
  const [activeTab, setActiveTab] = useState('my-workflows');
  
  const workflowTemplates = [
    {
      id: 'literature-review',
      name: 'Literature Review Pipeline',
      description: 'Search, filter, embed, cluster, summarize, and visualize papers for a comprehensive literature review.',
      nodes: 6,
      complexity: 'Medium',
    },
    {
      id: 'paper-deep-dive',
      name: 'Paper Deep Dive',
      description: 'Extract, chunk, embed, store, analyze, and Q&A for in-depth understanding of a single paper.',
      nodes: 6,
      complexity: 'High',
    },
    {
      id: 'quick-summary',
      name: 'Quick Summary',
      description: 'Quickly extract key points and generate a concise summary of a paper.',
      nodes: 3,
      complexity: 'Low',
    },
  ];
  
  const myWorkflows = [
    {
      id: 1,
      name: 'AI Research Review',
      description: 'Literature review of recent AI research papers',
      template: 'Literature Review Pipeline',
      created: '2023-05-10',
      lastRun: '2023-05-15',
    },
    {
      id: 2,
      name: 'Transformer Architecture Analysis',
      description: 'Deep dive into transformer architecture papers',
      template: 'Paper Deep Dive',
      created: '2023-05-05',
      lastRun: '2023-05-12',
    },
  ];

  const renderTab = () => {
    switch (activeTab) {
      case 'my-workflows':
        return (
          <div className="my-workflows">
            <div className="workflows-header">
              <h2>My Workflows</h2>
              <button className="btn btn-primary">Create New Workflow</button>
            </div>
            
            <div className="workflows-list">
              {myWorkflows.map(workflow => (
                <div className="workflow-card" key={workflow.id}>
                  <h3 className="workflow-name">{workflow.name}</h3>
                  <p className="workflow-description">{workflow.description}</p>
                  <div className="workflow-meta">
                    <span>Template: {workflow.template}</span>
                    <span>Created: {workflow.created}</span>
                    <span>Last Run: {workflow.lastRun}</span>
                  </div>
                  <div className="workflow-actions">
                    <button className="btn btn-outline">Edit</button>
                    <button className="btn btn-outline">Delete</button>
                    <button className="btn btn-primary">Run</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );
      case 'templates':
        return (
          <div className="workflow-templates">
            <h2>Workflow Templates</h2>
            <p className="templates-description">
              Start with a pre-configured workflow template or create your own custom workflow.
            </p>
            
            <div className="templates-list">
              {workflowTemplates.map(template => (
                <div className="template-card" key={template.id}>
                  <h3 className="template-name">{template.name}</h3>
                  <p className="template-description">{template.description}</p>
                  <div className="template-meta">
                    <span>Nodes: {template.nodes}</span>
                    <span>Complexity: {template.complexity}</span>
                  </div>
                  <button className="btn btn-primary">Use Template</button>
                </div>
              ))}
            </div>
          </div>
        );
      case 'builder':
        return (
          <div className="workflow-builder">
            <div className="builder-header">
              <h2>Workflow Builder</h2>
              <div className="builder-actions">
                <button className="btn btn-outline">Save</button>
                <button className="btn btn-primary">Run Workflow</button>
              </div>
            </div>
            
            <div className="builder-container">
              <div className="builder-sidebar">
                <h3>Available Nodes</h3>
                <div className="node-categories">
                  <div className="node-category">
                    <h4>Input</h4>
                    <div className="node-list">
                      <div className="node-item" draggable="true">Search Papers</div>
                      <div className="node-item" draggable="true">Upload Paper</div>
                    </div>
                  </div>
                  <div className="node-category">
                    <h4>Processing</h4>
                    <div className="node-list">
                      <div className="node-item" draggable="true">Extract Text</div>
                      <div className="node-item" draggable="true">Chunk Content</div>
                      <div className="node-item" draggable="true">Embed Text</div>
                      <div className="node-item" draggable="true">Analyze</div>
                    </div>
                  </div>
                  <div className="node-category">
                    <h4>Output</h4>
                    <div className="node-list">
                      <div className="node-item" draggable="true">Summarize</div>
                      <div className="node-item" draggable="true">Visualize</div>
                      <div className="node-item" draggable="true">Q&A</div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="workflow-canvas">
                <div className="canvas-placeholder">
                  <p>Drag and drop nodes here to build your workflow</p>
                  <p>Connect nodes to create a processing pipeline</p>
                </div>
              </div>
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="workflows-section">
      <h1>Workflows</h1>
      
      <div className="tabs">
        <button 
          className={`tab ${activeTab === 'my-workflows' ? 'active' : ''}`}
          onClick={() => setActiveTab('my-workflows')}
        >
          My Workflows
        </button>
        <button 
          className={`tab ${activeTab === 'templates' ? 'active' : ''}`}
          onClick={() => setActiveTab('templates')}
        >
          Templates
        </button>
        <button 
          className={`tab ${activeTab === 'builder' ? 'active' : ''}`}
          onClick={() => setActiveTab('builder')}
        >
          Workflow Builder
        </button>
      </div>
      
      <div className="tab-content">
        {renderTab()}
      </div>
    </div>
  );
}

export default Workflows;