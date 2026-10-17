// src/components/MultiplayerRoom.tsx
import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

interface Player {
  id: string;
  name: string;
  status: 'waiting' | 'ready';
}

const MultiplayerRoom: React.FC = () => {
  const navigate = useNavigate();
  const [roomCode, setRoomCode] = useState('');
  const [players, setPlayers] = useState<Player[]>([]);
  const [isHost, setIsHost] = useState(false);
  const [isCreatingRoom, setIsCreatingRoom] = useState(false);

  // دالة إنشاء غرفة جديدة
  const createNewRoom = async () => {
    setIsCreatingRoom(true);
    try {
      const playerName = localStorage.getItem('playerName') || 'لاعب';
      const response = await fetch('/api/rooms', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_name: playerName })
      });
      const data = await response.json();
      navigate(`/multiplayer?code=${data.room_code}`);
    } catch (error) {
      console.error('Error creating room:', error);
      alert('فشل في إنشاء الغرفة');
    } finally {
      setIsCreatingRoom(false);
    }
  };

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const code = params.get('code');

    if (code) {
      setRoomCode(code);
      fetchRoomData(code);
    } else {
      createNewRoom(); // إنشاء غرفة تلقائياً إذا لم يكن هناك كود
    }
  }, []);

  const fetchRoomData = async (code: string) => {
    try {
      const response = await fetch(`/api/rooms/${code}`);
      const data = await response.json();
      setPlayers(data.players);
      setIsHost(data.is_host);
    } catch (error) {
      console.error('Failed to fetch room data:', error);
    }
  };

  const copyRoomCode = () => {
    navigator.clipboard.writeText(roomCode);
    alert('تم نسخ كود الغرفة!');
  };

  if (isCreatingRoom) {
    return <div className="loading">جاري إنشاء الغرفة...</div>;
  }

  return (
    <div className="multiplayer-container">
      <h1>👥 غرفة اللعب الجماعي</h1>
      <div className="room-code-section">
        <p>كود الغرفة:</p>
        <div className="room-code" onClick={copyRoomCode}>
          {roomCode || '...'}
        </div>
        <button
          className="share-button"
          onClick={() => alert(`شارك هذا الكود: ${roomCode}`)}
        >
          مشاركة الكود
        </button>
      </div>

      <div className="players-grid">
        {players.map((player) => (
          <div key={player.id} className="player-card">
            <h3>{player.name}</h3>
            <p>{player.status === 'ready' ? 'جاهز' : 'في الانتظار'}</p>
          </div>
        ))}
      </div>

      {isHost && (
        <button
          className="start-button"
          onClick={() => {
            // هنا سيتم بدء اللعبة لجميع اللاعبين
            alert('تم بدء اللعبة لجميع المشاركين!');
          }}
        >
          بدء اللعبة
        </button>
      )}
    </div>
  );
};

export default MultiplayerRoom;