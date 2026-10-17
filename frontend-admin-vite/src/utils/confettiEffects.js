import confetti from 'canvas-confetti';

export const fireMiniConfetti = () => {
  confetti({
    particleCount: 30,
    spread: 40,
    origin: { y: 0.6 },
    colors: ['#ff0000', '#00ff00', '#0000ff']
  });
};

export const fireSuccessConfetti = () => {
  confetti({
    particleCount: 150,
    spread: 70,
    origin: { y: 0.6 },
    colors: ['#ff0000', '#00ff00', '#0000ff', '#ffff00', '#ff00ff']
  });
};