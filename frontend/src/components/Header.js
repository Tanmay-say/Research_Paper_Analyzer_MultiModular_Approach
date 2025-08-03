import React from 'react';
import './Header.css';

function Header() {
  return (
    <header className="header">
      <div className="logo">
        <h1>Research Paper Analysis Platform</h1>
      </div>
      <div className="header-actions">
        <button className="btn btn-secondary">Help</button>
        <button className="btn btn-primary">Sign In</button>
      </div>
    </header>
  );
}

export default Header;