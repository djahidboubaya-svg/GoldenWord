import React from 'react';
import { motion } from 'framer-motion';

interface TotalButtonProps {
  onCalculate: () => void;
}

const TotalButton: React.FC<TotalButtonProps> = ({ onCalculate }) => {
  return (
    <motion.button
      className="total-button"
      onClick={onCalculate}
      initial={{ opacity: 0, scale: 0 }}
      animate={{ opacity: 1, scale: 1 }}
      whileHover={{ scale: 1.1, backgroundColor: "#10b981" }}
      whileTap={{ scale: 0.9 }}
    >
      <span className="total-icon">🧮</span>
      <span className="total-text">احسب المجموع النهائي!</span>
      <span className="sparkle">✨</span>
    </motion.button>
  );
};

export default TotalButton;