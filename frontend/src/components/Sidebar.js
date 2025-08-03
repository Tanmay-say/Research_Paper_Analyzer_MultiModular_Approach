import React from 'react';
import './Sidebar.css';

function Sidebar({ activeSection, setActiveSection }) {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'papers', label: 'Papers', icon: '📄' },
    { id: 'workflows', label: 'Workflows', icon: '🔄' },
    { id: 'agents', label: 'Agents', icon: '🤖' },
    { id: 'search', label: 'Search', icon: '🔍' },
    { id: 'settings', label: 'Settings', icon: '⚙️' },
  ];

  return (
    <div className="sidebar">
      <nav className="sidebar-nav">
        <ul>
          {menuItems.map((item) => (
            <li 
              key={item.id} 
              className={activeSection === item.id ? 'active' : ''}
              onClick={() => setActiveSection(item.id)}
            >
              <span className="icon">{item.icon}</span>
              <span className="label">{item.label}</span>
            </li>
          ))}
        </ul>
      </nav>
      <div className="sidebar-footer">
        <div className="api-status">
          <div className="status-indicator online"></div>
          <span>APIs: Online</span>
        </div>
      </div>
    </div>
  );
}

export default Sidebar;