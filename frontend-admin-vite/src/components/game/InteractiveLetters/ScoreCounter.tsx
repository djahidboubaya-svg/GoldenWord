import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

interface ScoreCounterProps {
  points: number;
}

const ScoreCounter: React.FC<ScoreCounterProps> = ({ points }) => {
  const [displayPoints, setDisplayPoints] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setDisplayPoints(prev => {
        if (prev >= points) {
          clearInterval(timer);
          return points;
        }
        return prev + Math.ceil(points / 20);
      });
    }, 50);

    return () => clearInterval(timer);
  }, [points]);

  return (
    <motion.div
      className="score-counter"
      animate={{ scale: [1, 1.2, 1] }}
      transition={{ duration: 0.5 }}
    >
      🎯 النقاط: <span className="points-number">{displayPoints}</span>
    </motion.div>
  );
};

export default ScoreCounter;