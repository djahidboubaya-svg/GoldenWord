export const playLetterSound = () => {
  const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-retro-game-emergency-alarm-1000.mp3');
  audio.volume = 0.3;
  audio.play();
};

export const playSuccessSound = () => {
  const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-winning-chimes-2015.mp3');
  audio.volume = 0.5;
  audio.play();
};

export const playTotalSound = () => {
  const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-arcade-game-jump-coin-216.mp3');
  audio.volume = 0.4;
  audio.play();
};