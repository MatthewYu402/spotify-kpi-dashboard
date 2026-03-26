import React from "react";
import "./ListeningTrends.css"

import WeeklyListeningChart from "./WeeklyListeningChart";

export default function ListeningTrends() {
  return (
    <div className="trend-card">
      <div className="trend-label-container">
        <h2>Listening Trends</h2>
        <h3 className="trend-sub-label">Active volume across the last 7 days</h3>
      </div>
      <div className="trend-options">
        <div className="options-wrapper">
          <i className="fa-regular fa-calendar option-icon"></i>
        </div>
        <div className="options-wrapper">
          <i className="fa-solid fa-ellipsis-vertical option-icon"></i>
        </div>
      </div>
      <WeeklyListeningChart />
    </div>
  );
}