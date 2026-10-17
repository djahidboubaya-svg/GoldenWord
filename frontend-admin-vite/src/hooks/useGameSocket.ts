import { useEffect, useState } from 'react';
import socket from '../utils/socket';  // أزل المسافة الزائدة


interface Player {
  id: string;
  name: string;
}

const useGameSocket = () => {
  const [requests, setRequests] = useState<Player[]>([]);
  const [currentPlayer, setCurrentPlayer] = useState<Player | null>(null);

  useEffect(() => {
    const handlePlayerRegister = (player: Player) => {
      setRequests(prev => [...prev, player]);
    };

    socket.on('player-register', handlePlayerRegister);

    return () => {
      socket.off('player-register', handlePlayerRegister);
    };
  }, []);

  const approvePlayer = (playerId: string) => {
    socket.emit('host-approve', playerId);
    const player = requests.find(p => p.id === playerId);
    if (player) {
      setCurrentPlayer(player);
      setRequests(prev => prev.filter(p => p.id !== playerId));
    }
  };

  const rejectPlayer = (playerId: string) => {
    socket.emit('host-reject', playerId);
    setRequests(prev => prev.filter(p => p.id !== playerId));
  };

  return {
    requests,
    currentPlayer,
    approvePlayer,
    rejectPlayer
  };
};

export default useGameSocket;