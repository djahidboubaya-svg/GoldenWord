import React from 'react';
import { motion } from 'framer-motion';

interface FinalScoreDisplayProps {
  points: number;
}

const FinalScoreDisplay: React.FC<FinalScoreDisplayProps> = ({ points }) => {
  return (
    <motion.div
      className="final-score-display"
      initial={{ opacity: 0, y: 100 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.8, type: 'spring' }}
    >
      <div className="score-header">🎊 النتيجة النهائية 🎊</div>
      <motion.div
        className="final-points"
        animate={{
          scale: [1, 1.5, 1],
          rotate: [0, 5, -5, 0]
        }}
        transition={{ duration: 1, repeat: 3 }}
      >
        {points} نقطة!
      </motion.div>
      <div className="celebration">🎉 مبروك! 🎉</div>
    </motion.div>
  );
};

export default FinalScoreDisplay;