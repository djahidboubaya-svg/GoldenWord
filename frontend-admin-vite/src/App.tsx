
import { Routes, Route } from 'react-router-dom';
import GameControl from './pages/GameControl';
import PlayerEvaluationDisplay from './components/game/PlayerEvaluationDisplay';
import './App.css';

function App() {
  return (
    <div className="App">
      <Routes>
        <Route path="/" element={<GameControl />} />
        <Route
          path="/player-evaluation"
          element={
            <PlayerEvaluationDisplay
              playerName={new URLSearchParams(window.location.search).get('player') || ''}
              submittedWord={new URLSearchParams(window.location.search).get('word') || ''}
              suggestedPrice={parseInt(new URLSearchParams(window.location.search).get('price') || '0')}
              scrambled={new URLSearchParams(window.location.search).get('scrambled') || ''}
              language={new URLSearchParams(window.location.search).get('lang') || 'ar'}
            />
          }
        />
      </Routes>
    </div>
  );
}

export default App;
