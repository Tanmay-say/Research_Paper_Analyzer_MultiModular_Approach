import React from 'react';
import './MainContent.css';
import { Dashboard, Papers, Workflows, Agents, Search, Settings } from './sections';

function MainContent({ activeSection }) {
  const renderSection = () => {
    switch (activeSection) {
      case 'dashboard':
        return <Dashboard />;
      case 'papers':
        return <Papers />;
      case 'workflows':
        return <Workflows />;
      case 'agents':
        return <Agents />;
      case 'search':
        return <Search />;
      case 'settings':
        return <Settings />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <main className="main-content">
      {renderSection()}
    </main>
  );
}

export default MainContent;