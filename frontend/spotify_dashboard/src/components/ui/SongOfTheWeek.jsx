import React from "react";
import "./SongOfTheWeek.css";

export default function SongOfTheWeek() {
  return (
    <div className="song-card">
      <p className="song-card-label">Song of the week</p>
      <div className="song-image-wrapper">
        <img className="song-card-image" src="https://i.scdn.co/image/ab67616d0000b273975493c69e395bf309144b81" alt="Artist" />
      </div>

      <div className="song-card-info">
        <div>
          <h2 className="song-name">Moon (Feat. Bon Iver)</h2>
          <span className="card-artist-info">Daniel Caeser - Son of Spergy</span>
        </div>
        <div className="song-metric-container">
          <div className="song-metric">
            <p className="song-metric-label">Weekly Streams</p>
            <span className="song-metric-value">2.4M</span>
          </div>

          <div className="song-metric">
            <p className="song-metric-label">Popularity</p>
            <span className="song-metric-value">98/100</span>
          </div>
        </div>
        <button className="play-now">Play Now</button>
      </div>
    </div>
  );
}