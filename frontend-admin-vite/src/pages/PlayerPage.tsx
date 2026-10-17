// src/pages/PlayerPage.tsx
import React, { useState } from 'react';
import axios from 'axios';

const PlayerPage: React.FC = () => {
  const [playerName, setPlayerName] = useState('');
  const [gameId, setGameId] = useState('');
  const [message, setMessage] = useState('');
  const [joined, setJoined] = useState(false);

  const handleJoin = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!playerName || !gameId) {
      setMessage('يرجى إدخال الاسم ورقم اللعبة.');
      return;
    }

    try {
      const response = await axios.post('http://localhost:5000/join-game', null, {
        params: {
          player_name: playerName,
          game_id: gameId
        }
      });

      setMessage(response.data);
      setJoined(true);
    } catch (error: any) {
      setMessage(error?.response?.data || 'حدث خطأ أثناء الاتصال بالخادم.');
    }
  };

  return (
    <div style={{ padding: '2rem', textAlign: 'center', fontFamily: 'Arial' }}>
      <h1>واجهة اللاعب</h1>

      {!joined ? (
        <form onSubmit={handleJoin}>
          <input
            type="text"
            placeholder="اسم اللاعب"
            value={playerName}
            onChange={(e) => setPlayerName(e.target.value)}
            required
            style={{ padding: '10px', margin: '10px', fontSize: '16px' }}
          />
          <input
            type="number"
            placeholder="رقم اللعبة"
            value={gameId}
            onChange={(e) => setGameId(e.target.value)}
            required
            style={{ padding: '10px', margin: '10px', fontSize: '16px' }}
          />
          <br />
          <button type="submit" style={{ padding: '10px 20px', fontSize: '16px' }}>
            انضمام
          </button>
        </form>
      ) : (
        <p>✅ تم الانضمام! انتظر بدء اللعبة...</p>
      )}

      {message && <p style={{ marginTop: '20px', color: 'green' }}>{message}</p>}
    </div>
  );
};

export default PlayerPage;
