import React from "react";
import "./TotalListeningTime.css"

export default function TotalListeningTime() {
  return(
    <div className="listening-card">
      <p className="card-label">Total Listening Time</p>
      <div className="listening-stat">
        <span className="stat-value">124.8</span>
        <span className="stat-unit">hrs</span>
      </div>

      <div className="listening-footer">
        <div className="footer-metric">
          <p className="footer-label">Vs. last month</p>
          <span className="footer-value">+12.4%</span>
        </div>
        <div className="footer-metric">
          <p className="footer-label">Peak hours</p>
          <span className="footer-value">22:00-01:00</span>
        </div>
      </div>
      <i className="fa-solid fa-chart-line chart-icon"></i>
    </div>
  );
}