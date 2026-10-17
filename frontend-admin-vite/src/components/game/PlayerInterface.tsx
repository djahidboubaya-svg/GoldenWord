import { useState } from 'react';
import axios from 'axios';
import { toast, ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

const PlayerInterface: React.FC = () => {
  const [playerName, setPlayerName] = useState<string>('');
const [, setRoomCode] = useState<string>('');
  const [quote, setQuote] = useState<string>('');
  const [scrambledLetters, setScrambledLetters] = useState<string>('');
  const [isJoined, setIsJoined] = useState<boolean>(false);

  const joinRoom = async () => {
    if (!playerName || !roomCode) {
      toast.warning('الرجاء إدخال اسم اللاعب وكود الغرفة');
      return;
    }

    try {
      const response = await axios.post('http://localhost:5000/api/multiplayer/join', {
        player_name: playerName,
        room_code: roomCode
      });

      setQuote(response.data.quote);
      setScrambledLetters(response.data.scrambled_letters);
      setIsJoined(true);
      toast.success('تم الانضمام للغرفة بنجاح!');

    } catch (error) {
      toast.error('فشل في الانضمام للغرفة');
    }
  };

  return (
    <div className="player-container">
      {!isJoined ? (
        <div className="join-form">
          <h2>انضم إلى اللعبة الجماعية</h2>
          <input
            type="text"
            placeholder="اسم اللاعب"
            value={playerName}
            onChange={(e) => setPlayerName(e.target.value)}
          />
          <input
            type="text"
            placeholder="كود الغرفة"
            value={roomCode}
            onChange={(e) => setRoomCode(e.target.value)}
          />
          <button onClick={joinRoom}>انضم الآن</button>
        </div>
      ) : (
        <div className="game-area">
          <h3>المقولة: {quote}</h3>
          <div className="scrambled-letters">
            {scrambledLetters.split('').map((letter, index) => (
              <span key={index} className="letter-tile">{letter}</span>
            ))}
          </div>
          <div className="input-area">
            <input type="text" placeholder="اكتب الكلمة هنا" />
            <button>تقديم الإجابة</button>
          </div>
        </div>
      )}
      <ToastContainer rtl={true} />
    </div>
  );
};
const [roomCode] = useState<string>('');


// في return نضيف:

export default PlayerInterface;