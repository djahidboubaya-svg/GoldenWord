import React from 'react';

interface PlayerGameUIProps {
  name: string;
}

export const PlayerGameUI: React.FC<PlayerGameUIProps> = ({ name }) => {
  return (
    <div className="game-ui">
      <h2>مرحباً {name}!</h2>
      {/* باقي محتوى الواجهة */}
    </div>
  );
};