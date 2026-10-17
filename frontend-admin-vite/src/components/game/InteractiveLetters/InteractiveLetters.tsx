import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import './InteractiveLetters.css';

interface InteractiveLettersProps {
  word: string;
  onTotalCalculate: (total: number) => void;
  language: string;
  onShowCalculation: (details: string[]) => void;
  getLetterImage: (letter: string) => string;
}

interface EvaluationModalProps {
  isOpen: boolean;
  onClose: () => void;
  letterData: {
    letter: string;
    position: number;
    price: number;
    order: number;
  } | null;
  language: string;
}

const EvaluationModal: React.FC<EvaluationModalProps> = ({
  isOpen,
  onClose,
  letterData,
  language
}) => {
  if (!isOpen || !letterData) return null;

  return (
    <div className="evaluation-modal" onClick={onClose}>
      <div className="evaluation-content" onClick={(e) => e.stopPropagation()}>
        <div className="evaluation-header">
          <h2 className="evaluation-title">
            {language === 'ar' ? 'تقييم الحرف' : 'Letter Evaluation'}
          </h2>
          <button className="close-modal" onClick={onClose}>
            &times;
          </button>
        </div>

        <div className="letter-details">
          <img
            src={`https://via.placeholder.com/80x80/3B82F6/FFFFFF?text=${letterData.letter}`}
            alt={letterData.letter}
            className="letter-image-large"
          />
          <div className="letter-info">
            <div className="letter-name">
              {language === 'ar' ? `حرف ${letterData.letter}` : `Letter ${letterData.letter}`}
            </div>
            <div className="letter-position">
              {language === 'ar' ? `الموقع: ${letterData.position}` : `Position: ${letterData.position}`}
            </div>
          </div>
        </div>

        <div className="calculation-details">
          <h3 className="calculation-title">
            {language === 'ar' ? 'تفاصيل حساب السعر' : 'Price Calculation Details'}
          </h3>
          <div className="calculation-steps">
            <div className="calculation-step">
              <span className="step-description">
                {language === 'ar' ? 'ترتيب الحرف في الأبجدية' : 'Letter order in alphabet'}
              </span>
              <span className="step-value">{letterData.order}</span>
            </div>
            <div className="calculation-step">
              <span className="step-description">
                {language === 'ar' ? 'موقع الحرف في الكلمة' : 'Letter position in word'}
              </span>
              <span className="step-value">{letterData.position}</span>
            </div>
            <div className="calculation-step">
              <span className="step-description">
                {language === 'ar' ? 'عملية الحساب (الترتيب × الموقع)' : 'Calculation (Order × Position)'}
              </span>
              <span className="step-value">
                {letterData.order} × {letterData.position}
              </span>
            </div>
            <div className="total-calculation">
              <span className="total-label">
                {language === 'ar' ? 'السعر النهائي:' : 'Final Price:'}
              </span>
              <span className="total-value">
                {letterData.price} {language === 'ar' ? 'نقطة' : 'points'}
              </span>
            </div>
          </div>
        </div>

        <div className="evaluation-footer">
          <button className="next-letter-btn" onClick={onClose}>
            <span>{language === 'ar' ? 'موافق' : 'OK'}</span>
            <i className="fas fa-check"></i>
          </button>
        </div>
      </div>
    </div>
  );
};

const InteractiveLetters: React.FC<InteractiveLettersProps> = ({
  word,
  onTotalCalculate,
  language,
  onShowCalculation,
  getLetterImage
}) => {
  const [collectedPoints, setCollectedPoints] = useState(0);
  const [pressedLetters, setPressedLetters] = useState<Set<number>>(new Set());
  const [calculationDetails, setCalculationDetails] = useState<string[]>([]);
  const [showTutorial, setShowTutorial] = useState(true);
  const [celebrating, setCelebrating] = useState(false);

  // حالات جديدة لإدارة نافذة التقييم
  const [isEvaluationModalOpen, setIsEvaluationModalOpen] = useState(false);
  const [selectedLetterData, setSelectedLetterData] = useState<{
    letter: string;
    position: number;
    price: number;
    order: number;
  } | null>(null);

  const getArabicLetterOrder = (letter: string): number => {
    const arabicMap: { [key: string]: number } = {
      'ا': 1, 'ب': 2, 'ت': 3, 'ث': 4, 'ج': 5, 'ح': 6, 'خ': 7, 'د': 8, 'ذ': 9, 'ر': 10,
      'ز': 11, 'س': 12, 'ش': 13, 'ص': 14, 'ض': 15, 'ط': 16, 'ظ': 17, 'ع': 18, 'غ': 19,
      'ف': 20, 'ق': 21, 'ك': 22, 'ل': 23, 'م': 24, 'ن': 25, 'ه': 26, 'و': 27, 'ي': 28,
      'ء': 29, 'ة': 30, 'ى': 31, 'ئ': 32, 'ؤ': 33, 'إ': 34, 'أ': 35, 'آ': 36
    };
    return arabicMap[letter] || 0;
  };

  const calculateLetterPrice = (letter: string, index: number): number => {
    const order = language === 'ar' ?
      (getArabicLetterOrder(letter)) || 0 :
      letter.toLowerCase().charCodeAt(0) - 'a'.charCodeAt(0) + 1;

    const position = index + 1;
    return order * position;
  };

  const handleLetterClick = (displayIndex: number, letter: string) => {
    // حساب الفهرس الأصلي بشكل صحيح للغة العربية
    const originalIndex = language === 'ar' ? word.length - displayIndex - 1 : displayIndex;

    if (pressedLetters.has(originalIndex)) return;

    // استخدام الفهرس الأصلي في الحسابات
    const price = calculateLetterPrice(letter, originalIndex);
    const order = language === 'ar' ?
      (getArabicLetterOrder(letter)) || 0 :
      letter.toLowerCase().charCodeAt(0) - 'a'.charCodeAt(0) + 1;

    // فتح نافذة التقييم هنا
    setSelectedLetterData({
      letter,
      position: originalIndex + 1,
      price,
      order
    });
    setIsEvaluationModalOpen(true);

    setCollectedPoints(prev => prev + price);
    setPressedLetters(prev => new Set(prev).add(originalIndex));

    const position = originalIndex + 1;
    const detail = language === 'ar'
      ? `${letter} → (الرتبة: ${order} × الموقع: ${position}) = ${price}`
      : `${letter} → (Order: ${order} × Position: ${position}) = ${price}`;

    setCalculationDetails(prev => [...prev, detail]);

    const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-retro-game-emergency-alarm-1000.mp3');
    audio.volume = 0.3;
    audio.play().catch(() => {});
  };

  const handleCalculateTotal = () => {
    onTotalCalculate(collectedPoints);
    onShowCalculation(calculationDetails);
    setCelebrating(true);

    const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-winning-chimes-2015.mp3');
    audio.volume = 0.5;
    audio.play().catch(() => {});

    setTimeout(() => setCelebrating(false), 3000);
  };

  const handleReset = () => {
    setCollectedPoints(0);
    setPressedLetters(new Set());
    setCalculationDetails([]);
    setIsEvaluationModalOpen(false);
    setSelectedLetterData(null);
  };

  const allLettersPressed = pressedLetters.size === word.length;

  // تأثيرات الاحتفال
  useEffect(() => {
    if (celebrating) {
      const timer = setTimeout(() => setCelebrating(false), 3000);
      return () => clearTimeout(timer);
    }
  }, [celebrating]);

  return (
    <div className={`interactive-letters-container ${language === 'ar' ? 'rtl-direction' : ''}`}>
      {/* نافذة التقييم المضافة */}
      <EvaluationModal
        isOpen={isEvaluationModalOpen}
        onClose={() => setIsEvaluationModalOpen(false)}
        letterData={selectedLetterData}
        language={language}
      />

      {/* تأثيرات الاحتفال */}
      <AnimatePresence>
        {celebrating && (
          <>
            {[...Array(30)].map((_, i) => (
              <motion.div
                key={i}
                className="celebration-particle"
                initial={{ opacity: 1, scale: 0 }}
                animate={{
                  opacity: 0,
                  scale: 1,
                  x: Math.random() * 400 - 200,
                  y: Math.random() * 400 - 200,
                }}
                transition={{ duration: 1.5 + Math.random() * 1.5 }}
                style={{
                  left: `${50 + Math.random() * 10}%`,
                  top: `${50 + Math.random() * 10}%`,
                }}
              >
                {['✨', '🎉', '⭐', '🎯', '🔤'][Math.floor(Math.random() * 5)]}
              </motion.div>
            ))}
          </>
        )}
      </AnimatePresence>

      {/* الشعار مع تحسينات */}
      <motion.div
        className="logo-container"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
      >
        <motion.div
          className="logo-text"
          animate={{
            scale: [1, 1.05, 1],
            textShadow: [
              "0 0 10px rgba(255,255,255,0.5)",
              "0 0 20px rgba(59,130,246,0.6)",
              "0 0 10px rgba(255,255,255,0.5)"
            ]
          }}
          transition={{ duration: 3, repeat: Infinity }}
        >
          لِكُلِّ حَرْفٍ سِعْرٌ وَلِكُلِّ كَلِمَةٍ ثَمَنٌ
        </motion.div>
        <motion.span
          className="logo-decoration"
          animate={{ y: [0, -10, 0], rotate: [0, 10, 0] }}
          transition={{ duration: 6, repeat: Infinity }}
        >
          ✨
        </motion.span>
        <motion.span
          className="logo-decoration"
          animate={{ y: [0, -8, 0], rotate: [0, -5, 0] }}
          transition={{ duration: 5, repeat: Infinity, delay: 1 }}
        >
          🔤
        </motion.span>
      </motion.div>

      {/* تعليمات تفاعلية */}
      <AnimatePresence>
        {showTutorial && pressedLetters.size === 0 && (
          <motion.div
            className="tutorial-box"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.5 }}
          >
            <div className="tutorial-content">
              <h3>كيفية اللعب</h3>
              <p>انقر على الحروف بالترتيب لمعرفة قيمتها!</p>
              <p>كل حرف له قيمة تعتمد على ترتيبه في الأبجدية وموقعه في الكلمة</p>
              <motion.button
                className="tutorial-close-btn"
                onClick={() => setShowTutorial(false)}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                فهمت!
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* صف الحروف */}
      <div className="interactive-letters-row">
        {word.split('').map((letter, index) => {
          const isPressed = pressedLetters.has(index);
          const price = calculateLetterPrice(letter, index);

          return (
            <motion.button
              key={index}
              className={`interactive-letter-btn ${isPressed ? 'pressed' : ''}`}
              onClick={() => !isPressed && handleLetterClick(index, letter)}
              disabled={isPressed}
              whileHover={isPressed ? {} : { scale: 1.1, boxShadow: "0 5px 15px rgba(0,0,0,0.2)" }}
              whileTap={{ scale: 0.9 }}
              initial={{ opacity: 0, y: 50 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
            >
              <div className="letter-container">
                <img
                  src={getLetterImage(letter)}
                  alt={letter}
                  className="interactive-letter-image"
                  onError={(e: React.SyntheticEvent<HTMLImageElement>) => {
                    e.currentTarget.src = 'https://via.placeholder.com/40x40/3B82F6/FFFFFF?text=?';
                  }}
                />
                {!isPressed && (
                  <motion.div
                    className="letter-hint"
                    animate={{ opacity: [0.5, 1, 0.5] }}
                    transition={{ duration: 2, repeat: Infinity }}
                  >
                    انقرني!
                  </motion.div>
                )}
              </div>

              <AnimatePresence>
                {!isPressed && (
                  <motion.span
                    className="interactive-letter-price-bubble"
                    initial={{ opacity: 0, scale: 0 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0 }}
                  >
                    +{price}
                  </motion.span>
                )}
              </AnimatePresence>

              {isPressed && (
                <motion.span
                  className="interactive-checkmark"
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                >
                  ✓
                </motion.span>
              )}
            </motion.button>
          );
        })}
      </div>

      {/* عداد النقاط مع تحسينات */}
      <div className="score-counter-container">
        <motion.div
          className="interactive-score-counter"
          animate={{ scale: collectedPoints > 0 ? [1, 1.2, 1] : 1 }}
          transition={{ duration: 0.5 }}
        >
          <span className="score-icon">🎯</span>
          النقاط: <span className="interactive-points-number">{collectedPoints}</span>
        </motion.div>

        <motion.button
          className="reset-button"
          onClick={handleReset}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          🔄 إعادة
        </motion.button>
      </div>

      {/* زر المجموع النهائي */}
      <AnimatePresence>
        {allLettersPressed && (
          <motion.button
            className="interactive-total-button"
            onClick={handleCalculateTotal}
            initial={{ opacity: 0, scale: 0 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0 }}
            whileHover={{ scale: 1.1, boxShadow: "0 5px 20px rgba(16, 185, 129, 0.4)" }}
            whileTap={{ scale: 0.9 }}
          >
            <span className="interactive-total-icon">🧮</span>
            <span className="interactive-total-text">احسب المجموع النهائي!</span>
            <span className="interactive-sparkle">✨</span>
          </motion.button>
        )}
      </AnimatePresence>

      {/* شريط التقدم */}
      <div className="progress-container">
        <div className="progress-label">
          تقدم: {pressedLetters.size} / {word.length}
        </div>
        <div className="progress-bar">
          <motion.div
            className="progress-fill"
            initial={{ width: 0 }}
            animate={{ width: `${(pressedLetters.size / word.length) * 100}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
      </div>
    </div>
  );
};

export default InteractiveLetters;