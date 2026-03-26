import { useState } from 'react'
import './App.css'
import Navbar from './components/layout/Navbar'
import Topbar from './components/layout/Topbar'
import TotalListeningTime from './components/ui/TotalListeningTime'
import ArtistOfTheWeek from './components/ui/ArtistOfTheWeek'
import SongOfTheWeek from './components/ui/SongOfTheWeek'
import ListeningTrends from './components/ui/ListeningTrends'
import RecentlyPlayed from './components/ui/RecentlyPlayed'

function App() {
  const [isExpanded, setIsExpanded] = useState(false);

  function handleHamburgerClick() {
    setIsExpanded(prev => !prev)
    console.log(`State changed: ${isExpanded}`)
  }

  return (
    <div className="app-layout">
      <Navbar 
        isExpanded={isExpanded}
        onHamburgerClick={handleHamburgerClick}
      />
      <div className="main-wrapper">
        <Topbar />
        <div className="content">
          <div className="home-grid">
            <TotalListeningTime />
            <ArtistOfTheWeek />
            <SongOfTheWeek />
            <ListeningTrends />
            <RecentlyPlayed />
          </div>
        </div>
      </div>
    </div>
    
  )
}

export default App
