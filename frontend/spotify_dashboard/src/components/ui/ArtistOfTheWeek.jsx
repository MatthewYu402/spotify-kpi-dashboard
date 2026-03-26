import React from "react";
import "./ArtistOfTheWeek.css";

export default function ArtistOfWeekCard() {
  return (
    <div className="artist-card">
      <img className="artist-card-image" src="https://i.scdn.co/image/ab67616d0000b273975493c69e395bf309144b81" alt="Artist" />
      <div className="artist-card-fade" />
      <div className="artist-card-label-container">
        <div className="label-container">
          <span className="artist-card-label">Artist of the week</span>
        </div>
      </div>

      <div className="artist-card-content">
        <h2 className="artist-name">The Midnight Pulse</h2>
        <p className="artist-genre">Experimental Synthwave</p>
        <div className="artist-footer">
          <div>
            <p className="footer-label">Total plays</p>
            <span className="footer-value">1,402</span>
          </div>
          <i className="fa-solid fa-arrow-right artist-arrow-icon" />
        </div>
      </div>
    </div>
  )
}