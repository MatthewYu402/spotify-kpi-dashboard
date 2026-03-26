import React from 'react'
import './Navbar.css'

export default function Navbar({ isExpanded, onHamburgerClick }) {
  const navItems = [
    { label: "Home", path: '/', icon: 'fa-solid fa-house' },
    { label: "Insights", path: '/insights', icon: 'fa-regular fa-lightbulb' },
    { label: "Library", path: '/library', icon: 'fa-solid fa-lines-leaning' },
    { label: "Visualizations", path: '/Visualization', icon: 'fa-solid fa-chart-pie' },
    { label: "Timeline", path: '/timeline', icon: 'fa-solid fa-route' },
    { label: "Settings", path: '/settings', icon: 'fa-solid fa-gear' },
  ]

  return (
    <div className={`navbar-container ${isExpanded ? 'navbar-container-expanded' : ''}`
    } >
      <div className="navbar">
        <div className="hamburger-menu" onClick={onHamburgerClick}>
          <i className="fa-solid fa-bars hamburger-icon"></i>
        </div>
        <div className="divider">{/* separate element for line */}</div>
        <div className="nav-links">
          {navItems.map((item) => (
            <div key={item.path} className="nav-item">
              <i className={`${item.icon} nav-icon`}></i>
              <span className="nav-label">{item.label}</span>
              <div className="nav-tooltip">{item.label}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}