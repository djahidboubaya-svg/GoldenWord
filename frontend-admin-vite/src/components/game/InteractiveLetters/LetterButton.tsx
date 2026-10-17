import React from 'react';
import { motion } from 'framer-motion';

interface LetterButtonProps {
  letter: string;
  price: number;
  isPressed: boolean;
  onPress: () => void;
}

const LetterButton: React.FC<LetterButtonProps> = ({
  letter,
  price,
  isPressed,
  onPress
}) => {
  return (
    <motion.button
      className={`letter-btn ${isPressed ? 'pressed' : ''}`}
      onClick={onPress}
      disabled={isPressed}
      whileHover={{ scale: isPressed ? 1 : 1.1, y: isPressed ? 0 : -5 }}
      whileTap={{ scale: 0.9 }}
      initial={{ opacity: 0, y: 50 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <span className="letter-char">{letter}</span>
      <span className="letter-price">+{price}</span>
      {isPressed && (
        <motion.span
          className="checkmark"
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ delay: 0.2 }}
        >
          ✓
        </motion.span>
      )}
    </motion.button>
  );
};

export default LetterButton;