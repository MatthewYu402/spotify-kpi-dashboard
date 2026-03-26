import React from "react";
import "./Topbar.css"

export default function Topbar() {
  return(
    <div className="topbar-container">
      <div className="topbar">
        <div className="topbar-left">
          <span className="topbar-title">Home</span>
        </div>

        <div className="topbar-right">
          <div className="search-bar-container">
            <i className="fa-solid fa-magnifying-glass search-icon"></i>
            <input type="text" className="search-input" placeholder="Explore catalog..."></input>
          </div>
          <i className="fa-regular fa-bell bell-icon"></i>
          <i className="fa-solid fa-gear gear-icon"></i>
        </div>
      </div>
    </div>
  );
}