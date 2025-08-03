import React from 'react';
import './Dashboard.css';

function Dashboard() {
  const stats = [
    { label: 'Papers Analyzed', value: 42, icon: '📄' },
    { label: 'Workflows Created', value: 8, icon: '🔄' },
    { label: 'Agents Used', value: 5, icon: '🤖' },
    { label: 'API Calls', value: 156, icon: '📡' },
  ];

  const recentPapers = [
    { id: 1, title: 'Attention Is All You Need', authors: 'Vaswani et al.', date: '2023-05-15' },
    { id: 2, title: 'BERT: Pre-training of Deep Bidirectional Transformers', authors: 'Devlin et al.', date: '2023-05-10' },
    { id: 3, title: 'GPT-4 Technical Report', authors: 'OpenAI', date: '2023-05-01' },
  ];

  return (
    <div className="dashboard">
      <h1>Dashboard</h1>
      
      <div className="stats-container">
        {stats.map((stat, index) => (
          <div className="stat-card" key={index}>
            <div className="stat-icon">{stat.icon}</div>
            <div className="stat-value">{stat.value}</div>
            <div className="stat-label">{stat.label}</div>
          </div>
        ))}
      </div>

      <div className="dashboard-row">
        <div className="dashboard-card recent-papers">
          <h2>Recent Papers</h2>
          <table>
            <thead>
              <tr>
                <th>Title</th>
                <th>Authors</th>
                <th>Date</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {recentPapers.map(paper => (
                <tr key={paper.id}>
                  <td>{paper.title}</td>
                  <td>{paper.authors}</td>
                  <td>{paper.date}</td>
                  <td>
                    <button className="btn-icon">📊</button>
                    <button className="btn-icon">📝</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="dashboard-card api-status">
          <h2>API Status</h2>
          <div className="api-list">
            <div className="api-item">
              <div className="api-name">Groq</div>
              <div className="api-usage">
                <div className="progress-bar">
                  <div className="progress" style={{ width: '30%' }}></div>
                </div>
                <div className="usage-text">30% (9/30 requests)</div>
              </div>
            </div>
            <div className="api-item">
              <div className="api-name">NVIDIA</div>
              <div className="api-usage">
                <div className="progress-bar">
                  <div className="progress" style={{ width: '5%' }}></div>
                </div>
                <div className="usage-text">5% (50/1000 requests)</div>
              </div>
            </div>
            <div className="api-item">
              <div className="api-name">Together AI</div>
              <div className="api-usage">
                <div className="progress-bar">
                  <div className="progress" style={{ width: '40%' }}></div>
                </div>
                <div className="usage-text">40% ($10/$25 credits)</div>
              </div>
            </div>
            <div className="api-item">
              <div className="api-name">Cohere</div>
              <div className="api-usage">
                <div className="progress-bar">
                  <div className="progress" style={{ width: '15%' }}></div>
                </div>
                <div className="usage-text">15% (150/1000 calls)</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;