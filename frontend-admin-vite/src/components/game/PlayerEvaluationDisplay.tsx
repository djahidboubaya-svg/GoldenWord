import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import './PlayerEvaluationDisplay.css';
import SwipeAction from './SwipeAction';
import confetti from 'canvas-confetti';
import ReactDOM from 'react-dom';

// مكون نافذة تفاصيل الحرف
interface LetterDetailsModalProps {
  isOpen: boolean;
  onClose: () => void;
  letter: string;
  position: number;
  price: number;
  language: string;
  getLetterImage: (letter: string) => string;
}

const LetterDetailsModal: React.FC<LetterDetailsModalProps> = ({
  isOpen,
  onClose,
  letter,
  position,
  price,
  language,
  getLetterImage
}) => {
  const modalRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (modalRef.current && !modalRef.current.contains(event.target as Node)) {
        onClose();
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      document.body.style.overflow = 'hidden';
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.body.style.overflow = 'unset';
    };
  }, [isOpen, onClose]);

  const getLetterOrder = (letter: string): number => {
    if (language === 'ar') {
      const arabicLetterMap: { [key: string]: number } = {
        'ا': 1, 'ب': 2, 'ت': 3, 'ث': 4, 'ج': 5, 'ح': 6, 'خ': 7, 'د': 8, 'ذ': 9, 'ر': 10,
        'ز': 11, 'س': 12, 'ش': 13, 'ص': 14, 'ض': 15, 'ط': 16, 'ظ': 17, 'ع': 18, 'غ': 19,
        'ف': 20, 'ق': 21, 'ك': 22, 'ل': 23, 'م': 24, 'ن': 25, 'ه': 26, 'و': 27, 'ي': 28
      };
      return arabicLetterMap[letter] || 0;
    } else {
      return letter.toLowerCase().charCodeAt(0) - 'a'.charCodeAt(0) + 1;
    }
  };

  const order = getLetterOrder(letter);

  return ReactDOM.createPortal(
    <AnimatePresence>
      {isOpen && (
        <motion.div
          className="modal-overlay"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
        >
          <motion.div
            ref={modalRef}
            className="letter-details-modal"
            initial={{ scale: 0.8, opacity: 0, y: 50 }}
            animate={{ scale: 1, opacity: 1, y: 0 }}
            exit={{ scale: 0.8, opacity: 0, y: 50 }}
            transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          >
            <div className="modal-content">
              <div className="calculation-details">
                <div className="letter-display-center">
                  <img
                    src={getLetterImage(letter)}
                    alt={letter}
                    className="modal-letter-image"
                    onError={(e: React.SyntheticEvent<HTMLImageElement>) => {
                      e.currentTarget.src = 'http://localhost:5000/static/letters/placeholder.png';
                    }}
                  />
                  <span className="letter-text">{letter.toUpperCase()}</span>
                </div>

                <div className="detail-row">
                  <span className="detail-value">{order}</span>
                  <span className="detail-label">:الترتيب الأبجدي</span>
                </div>

                <div className="detail-row">
                  <span className="detail-value">{position}</span>
                  <span className="detail-label">:الموقع في الكلمة</span>
                </div>

                <motion.div
                  className="price-line"
                  initial={{ opacity: 0, scale: 0.6, y: 20 }}
                  animate={{ opacity: 1, scale: 1, y: 0 }}
                  transition={{ delay: 0.4, type: 'spring', stiffness: 400, damping: 25 }}
                >
                  <span className="formula-text">
                    {order} × {position} = سعر الحرف: {price}
                  </span>
                </motion.div>
              </div>
            </div>

            <motion.div
              className="modal-footer"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.5 }}
            >
              <button className="modal-ok-btn" onClick={onClose}>
                حسناً
              </button>
            </motion.div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>,
    document.body
  );
};

// مكون عرض النتيجة المتحركة
interface SuspenseScoreProps {
  value: number;
  onDone?: () => void;
}

const SuspenseScore: React.FC<SuspenseScoreProps> = ({ value, onDone }) => {
  const [display, setDisplay] = useState(0);
  const audioRef = useRef<HTMLAudioElement>(null);

  useEffect(() => {
    setDisplay(0);
    let current = 0;
    const step = Math.max(1, Math.floor(value / 60));
    const timer = setInterval(() => {
      current += step;
      if (current >= value) {
        current = value;
        clearInterval(timer);
        if (onDone) onDone();
      }
      setDisplay(current);
      if (audioRef.current) {
        audioRef.current.currentTime = 0;
        audioRef.current.play().catch(() => {});
      }
    }, 16);

    return () => clearInterval(timer);
  }, [value, onDone]);

  return (
    <motion.div
      className="suspense-score"
      initial={{ scale: 0.5, opacity: 0, rotate: -180 }}
      animate={{ scale: 1, opacity: 1, rotate: 0 }}
      transition={{ type: 'spring', stiffness: 260, damping: 20 }}
    >
      <audio ref={audioRef} preload="auto">
        <source src="https://assets.mixkit.co/sfx/preview/mixkit-quick-jump-arcade-game-239.mp3" type="audio/mpeg" />
      </audio>

      <motion.div
        className="score-circle"
        animate={{
          scale: [1, 1.2, 1],
          boxShadow: [
            '0 0 0px rgba(251,191,36,0)',
            '0 0 40px rgba(251,191,36,0.8)',
            '0 0 0px rgba(251,191,36,0)'
          ]
        }}
        transition={{
          repeat: Infinity,
          repeatType: 'mirror',
          duration: 0.8,
          ease: 'easeInOut'
        }}
      >
        <span className="score-number">{display}</span>
      </motion.div>

      <motion.div
        className="score-label"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.5 }}
      >
        النتيجة النهائية
      </motion.div>
    </motion.div>
  );
};

// الواجهة الرئيسية
interface PlayerEvaluationDisplayProps {
  playerName: string;
  submittedWord: string;
  suggestedPrice: number;
  scrambled: string;
  language: string;
}

const PlayerEvaluationDisplay: React.FC<PlayerEvaluationDisplayProps> = ({
  playerName,
  submittedWord,
  suggestedPrice,
  scrambled,
  language
}) => {
  const [showRealWord, setShowRealWord] = useState(false);
  const [actualLanguage, setActualLanguage] = useState(language);
  const [showButtons, setShowButtons] = useState(false);
  const [isPriceCorrect, setIsPriceCorrect] = useState<boolean | null>(null);
  const [isWordAccepted, setIsWordAccepted] = useState<boolean | null>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [finalScore, setFinalScore] = useState<number | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  const [selectedLetter, setSelectedLetter] = useState<{
    letter: string;
    position: number;
    price: number;
  } | null>(null);

  const [showLetterModal, setShowLetterModal] = useState(false);
  const [clickedLetters, setClickedLetters] = useState<{[key: string]: boolean}>({});
  const [accumulatedScore, setAccumulatedScore] = useState(0);
  const [showScoreAnimation, setShowScoreAnimation] = useState(false);
  const [addedScores, setAddedScores] = useState<{[key: string]: boolean}>({});
  const [allLettersClicked, setAllLettersClicked] = useState(false);

  // 🔥 دالة حفظ النتيجة في قاعدة البيانات
  const saveFinalResultToServer = async (score: number): Promise<boolean> => {
    setIsSaving(true);
    try {
      const urlParams = new URLSearchParams(window.location.search);
      const roomCode = urlParams.get('room');

      if (!roomCode) {
        alert('❌ خطأ: لا يوجد رمز غرفة في الرابط');
        return false;
      }

      // حساب السعر النهائي للكلمة
      const wordPriceResult = calculateWordPrice(submittedWord);
      const calculatedPrice = wordPriceResult.total;

      const resultData = {
        player_name: playerName,
        room_code: roomCode,
        submitted_word: submittedWord,
        suggested_price: suggestedPrice,
        calculated_price: calculatedPrice,
        final_score: score,
        is_word_accepted: isWordAccepted,
        is_price_correct: isPriceCorrect,
        language: actualLanguage,
        scrambled_letters: scrambled
      };

      console.log('💾 إرسال النتيجة النهائية:', resultData);

      const response = await fetch('http://localhost:5000/api/game/save-final-result', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(resultData)
      });

      console.log('📥 حالة الرد:', response.status, response.statusText);

      if (!response.ok) {
        throw new Error(`خطأ في الخادم: ${response.status}`);
      }

      const result = await response.json();
      console.log('✅ رد الخادم:', result);

      if (result.success) {
        console.log('✅ تم حفظ النتيجة بنجاح!');
        return true;
      } else {
        console.error('❌ فشل الحفظ:', result.error);
        alert(`خطأ: ${result.error || 'فشل الحفظ'}`);
        return false;
      }
    } catch (error) {
      console.error('❌ خطأ في الاتصال:', error);
      alert('❌ فشل الاتصال بالخادم');
      return false;
    } finally {
      setIsSaving(false);
    }
  };

  // دالة للتحقق من الحفظ المسبق
  const checkIfResultAlreadySaved = async (): Promise<boolean> => {
    try {
      const urlParams = new URLSearchParams(window.location.search);
      const roomCode = urlParams.get('room');

      if (!roomCode) return false;

      const response = await fetch(
        `http://localhost:5000/api/game/check-result?player_name=${encodeURIComponent(playerName)}&room_code=${encodeURIComponent(roomCode)}&submitted_word=${encodeURIComponent(submittedWord)}`
      );

      if (!response.ok) return false;

      const data = await response.json();
      return data.exists || false;
    } catch (error) {
      console.error('خطأ في التحقق:', error);
      return false;
    }
  };

  // useEffect للشاشة الكاملة
  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(!!document.fullscreenElement);
    };
    document.addEventListener('fullscreenchange', handleFullscreenChange);

    return () => {
      document.removeEventListener('fullscreenchange', handleFullscreenChange);
    };
  }, []);

  // اكتشاف اللغة الفعلية
  useEffect(() => {
    const arabicRegex = /[\u0600-\u06FF]/;
    setActualLanguage(arabicRegex.test(submittedWord) ? 'ar' : language === 'ar' ? 'fr' : language);
  }, [submittedWord, language]);

  // التحقق عند نقر جميع الحروف
  useEffect(() => {
    if (showRealWord && submittedWord) {
      const totalLetters = submittedWord.length;
      const clickedCount = Object.keys(addedScores).length;

      if (clickedCount === totalLetters && !allLettersClicked) {
        setAllLettersClicked(true);
        const isCorrect = accumulatedScore === suggestedPrice;
        setIsPriceCorrect(isCorrect);

        if (isCorrect) {
          fireConfetti(3);
        }
      }
    }
  }, [addedScores, accumulatedScore, suggestedPrice, showRealWord, submittedWord, allLettersClicked]);

  // دوال مساعدة
  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(err => console.error('Error entering fullscreen:', err));
    } else {
      document.exitFullscreen();
    }
  };

  const arabicLetterMap: { [key: string]: string } = {
    'ا': 'alif', 'ب': 'ba', 'ت': 'ta', 'ث': 'tha', 'ج': 'jim',
    'ح': 'haa', 'خ': 'kha', 'د': 'dal', 'ذ': 'dhal', 'ر': 'ra',
    'ز': 'zay', 'س': 'sin', 'ش': 'shin', 'ص': 'sad', 'ض': 'dad',
    'ط': 'tah', 'ظ': 'thaa', 'ع': 'ayn', 'غ': 'ghayn', 'ف': 'fa',
    'ق': 'qaf', 'ك': 'kaf', 'ل': 'lam', 'م': 'mim', 'ن': 'nun',
    'ه': 'ha', 'و': 'waw', 'ي': 'ya'
  };

  const fireConfetti = (intensity: number = 1) => {
    try {
      confetti({
        particleCount: Math.floor(150 * intensity),
        spread: Math.floor(70 * intensity),
        origin: { y: 0.6 },
        colors: ['#93c5fd', '#3b82f6', '#1e40af', '#1d4ed8', '#fbbf24'],
        scalar: 1.2 * intensity
      });
    } catch (error) {
      console.error('Confetti error:', error);
    }
  };

  const getLetterImage = (letter: string): string => {
    if (actualLanguage === 'ar') {
      const arabicLetter = arabicLetterMap[letter] || letter;
      return `http://localhost:5000/static/letters/lettre_ar_${arabicLetter}.png`;
    }
    return `http://localhost:5000/static/letters/lettre_fr_${letter.toLowerCase()}.png`;
  };

  const getLetterDirection = (lang: string): 'rtl' | 'ltr' => {
    return lang === 'ar' ? 'rtl' : 'ltr';
  };

  const calculateLetterPrice = (letter: string, position: number): number => {
    const alphabetOrder: { [key: string]: number } = actualLanguage === 'ar' ? {
      'ا': 1, 'ب': 2, 'ت': 3, 'ث': 4, 'ج': 5, 'ح': 6, 'خ': 7, 'د': 8, 'ذ': 9, 'ر': 10,
      'ز': 11, 'س': 12, 'ش': 13, 'ص': 14, 'ض': 15, 'ط': 16, 'ظ': 17, 'ع': 18, 'غ': 19,
      'ف': 20, 'ق': 21, 'ك': 22, 'ل': 23, 'م': 24, 'ن': 25, 'ه': 26, 'و': 27, 'ي': 28
    } : Object.fromEntries(
      'abcdefghijklmnopqrstuvwxyz'.split('').map((char, i) => [char, i + 1])
    );

    const char = letter.toLowerCase();
    const order = alphabetOrder[char] || 0;
    return order * position;
  };

  const calculateWordPrice = (word: string): { total: number; details: string[] } => {
    let total = 0;
    const details: string[] = [];

    for (let i = 0; i < word.length; i++) {
      const order = actualLanguage === 'ar'
        ? (Object.keys(arabicLetterMap).indexOf(word[i]) + 1) || 0
        : word[i].toLowerCase().charCodeAt(0) - 'a'.charCodeAt(0) + 1;

      const price = order * (i + 1);
      total += price;
      details.push(`${word[i].toUpperCase()} → (الرتبة: ${order} × الموقع: ${i+1}) = ${price}`);
    }

    return { total, details };
  };

  const handleLetterClick = (letter: string, position: number, index: number) => {
    const price = calculateLetterPrice(letter, position);
    setSelectedLetter({ letter, position, price });
    setShowLetterModal(true);

    setClickedLetters(prev => ({...prev, [index]: true}));

    if (!addedScores[`${letter}-${position}`]) {
      setAccumulatedScore(prev => {
        const newScore = prev + price;
        setShowScoreAnimation(true);
        setTimeout(() => setShowScoreAnimation(false), 1500);
        return newScore;
      });

      setAddedScores(prev => ({...prev, [`${letter}-${position}`]: true}));
    }
  };

  const revealWord = () => {
    setShowRealWord(true);
    setTimeout(() => setShowButtons(true), 600);
    fireConfetti(1.5);
  };

  const handleWordConfirmation = (confirmed: boolean) => {
    setIsWordAccepted(confirmed);
    if (confirmed) {
      fireConfetti(2);
    }
    setShowButtons(true);
  };

  // 🔥 دالة النتيجة النهائية - عند النقر على الزر
  const showFinalResult = async () => {
    try {
      console.log('🎯 بدء حساب النتيجة النهائية...');

      // 1. حساب سعر الكلمة
      const wordPriceResult = calculateWordPrice(submittedWord);
      const priceCorrect = wordPriceResult.total === suggestedPrice;
      setIsPriceCorrect(priceCorrect);

      // 2. حساب النتيجة النهائية
      let score = 0;
      if (isWordAccepted && priceCorrect) {
        score = wordPriceResult.total; // 100% إذا الكلمة صحيحة والسعر صحيح
      } else if (isWordAccepted || priceCorrect) {
        score = Math.floor(wordPriceResult.total / 2); // 50% إذا أحدهما فقط صحيح
      }
      // 0% إذا كلاهما خطأ

      console.log(`🧮 حساب النتيجة: الكلمة=${isWordAccepted}, السعر=${priceCorrect}, النتيجة=${score}`);

      setFinalScore(score);

      // 3. التحقق من الحفظ المسبق
      const alreadySaved = await checkIfResultAlreadySaved();

      if (!alreadySaved) {
        // 4. حفظ النتيجة في قاعدة البيانات
        const saved = await saveFinalResultToServer(score);

        if (saved) {
          // 5. إظهار رسالة نجاح
          console.log('✅ تم حفظ النتيجة النهائية بنجاح');
        } else {
          console.warn('⚠️ تم حساب النتيجة ولكن حدث خطأ في الحفظ');
        }
      } else {
        console.log('📌 النتيجة محفوظة مسبقاً');
        alert('📌 النتيجة محفوظة مسبقاً في قاعدة البيانات');
      }

    } catch (error) {
      console.error('❌ خطأ في حساب النتيجة النهائية:', error);
      alert('❌ حدث خطأ في حساب النتيجة النهائية');
    }
  };

  const handleNextPlayer = () => {
    if (window.opener && !window.opener.closed) {
      window.opener.postMessage({ type: 'refreshPlayers' }, '*');
      window.opener.focus();
    }
    setTimeout(() => {
      window.close();
    }, 300);
  };

  const letterAnimation = {
    rotate: [0, 10],
    y: [0, -5],
    transition: {
      repeat: Infinity,
      repeatType: "reverse" as const,
      duration: 3,
      delay: 0.1
    }
  };

  const hoverAnimation = {
    rotate: [0, -15],
    scale: 1.3,
    transition: { duration: 0.5 }
  };

  return (
    <div className="evaluation-container">
      <motion.button
        className="fullscreen-toggle"
        onClick={toggleFullscreen}
        initial={{ opacity: 0 }}
        animate={{ opacity: 0.7 }}
        whileHover={{ opacity: 1, scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
      >
        {isFullscreen ? '⤢' : '⤡'}
      </motion.button>

      {!showRealWord ? (
        <>
          <motion.div
            className="section scrambled-section"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.3, duration: 0.5 }}
          >
            <motion.h2 className="scrambled-title">الكلمة المشوشة</motion.h2>
            <div className="letters-row" style={{ direction: getLetterDirection(actualLanguage) }}>
              {scrambled.split('').map((letter, i) => (
                <motion.img
                  key={i}
                  src={getLetterImage(letter)}
                  alt={letter}
                  className="letter-image"
                  initial={{ rotate: 0, scale: 1 }}
                  animate={letterAnimation}
                  whileHover={hoverAnimation}
                  onError={(e: React.SyntheticEvent<HTMLImageElement>) => {
                    e.currentTarget.src = 'http://localhost:5000/static/letters/placeholder.png';
                  }}
                />
              ))}
            </div>
          </motion.div>

          <motion.button
            className="reveal-button"
            onClick={revealWord}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0, scale: [1, 1.05] }}
            transition={{ delay: 0.5, duration: 0.5 }}
            whileHover={{ scale: 1.2, backgroundColor: "#3b82f6" }}
            whileTap={{ scale: 0.9 }}
          >
            <motion.span className="button-icon">👁️</motion.span>
            <span className="button-text">كشف الاجابة</span>
          </motion.button>
        </>
      ) : (
        <AnimatePresence>
          <motion.div
            className="section answer-section"
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            transition={{ type: 'spring', stiffness: 100 }}
          >
            <motion.div className="player-header" initial={{ y: -50, opacity: 0 }} animate={{ y: 0, opacity: 1 }}>
              <motion.div className="player-name-tag" whileHover={{ scale: 1.05 }}>
                <span className="player-icon">👤</span>
                <span className="player-name">{playerName}</span>
              </motion.div>
            </motion.div>

            <motion.div
              className="score-counter"
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
            >
              <span className="score-counter-value">{accumulatedScore}</span>
              <span className="score-counter-label">:النقاط المتراكمة</span>
            </motion.div>

            <motion.div
              className="letters-row"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.3 }}
              style={{ direction: getLetterDirection(actualLanguage) }}
            >
              {submittedWord.split('').map((letter, i) => {
                const letterPrice = calculateLetterPrice(letter, i + 1);
                return (
                  <motion.div key={i} className="letter-container">
                    <motion.div
                      className={`letter-card ${clickedLetters[i] ? 'clicked' : ''}`}
                      initial={{ opacity: 0, y: 20, rotate: 180 }}
                      animate={{ opacity: 1, y: 0, rotate: 0 }}
                      transition={{ delay: i * 0.1, type: 'spring', stiffness: 200 }}
                      whileHover={{ scale: 1.1 }}
                      onClick={() => handleLetterClick(letter, i + 1, i)}
                    >
                      <img
                        src={getLetterImage(letter)}
                        alt={letter}
                        className="letter-image-card"
                        onError={(e: React.SyntheticEvent<HTMLImageElement>) => {
                          e.currentTarget.src = 'http://localhost:5000/static/letters/placeholder.png';
                        }}
                      />
                      <div className="letter-overlay">{letter.toUpperCase()}</div>
                    </motion.div>
                    <motion.span
                      className={`letter-price ${letterPrice > 20 ? 'high-value' : 'low-value'}`}
                      onClick={() => handleLetterClick(letter, i + 1, i)}
                      style={{ cursor: 'pointer' }}
                    >
                      {letterPrice}
                    </motion.span>
                  </motion.div>
                );
              })}
            </motion.div>

            <AnimatePresence>
              {showScoreAnimation && selectedLetter && (
                <motion.div
                  className="score-animation"
                  initial={{ opacity: 0, y: 0 }}
                  animate={{ opacity: 1, y: -50 }}
                  exit={{ opacity: 0 }}
                  transition={{ duration: 0.5 }}
                >
                  +{selectedLetter.price} نقطة!
                </motion.div>
              )}
            </AnimatePresence>

            <motion.div
              className="answer-details"
              initial={{ opacity: 0 }}
              animate={{ opacity: showButtons ? 1 : 0 }}
              transition={{ delay: showButtons ? 0.5 : 0 }}
            >
              <div className="word-price-container">
                <motion.div
                  className="price-display"
                  initial={{ x: -50 }}
                  animate={{ x: 0 }}
                  transition={{ type: 'spring', stiffness: 150 }}
                  whileHover={{ scale: 1.01 }}
                >
                  <div className="price-label-container">
                    <h4 className="price-label">الكلمة</h4>
                    {isWordAccepted !== null && (
                      <motion.span className={`word-status ${isWordAccepted ? 'accepted' : 'rejected'}`}>
                        {isWordAccepted ? '(صحيحة)' : '(خطأ)'}
                      </motion.span>
                    )}
                  </div>
                  <motion.div className="price-value word-text">{submittedWord}</motion.div>
                  {isWordAccepted === null && (
                    <SwipeAction
                      onConfirm={() => handleWordConfirmation(true)}
                      onReject={() => handleWordConfirmation(false)}
                    />
                  )}
                  {isWordAccepted !== null && (
                    <motion.div
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ type: "spring", stiffness: 300 }}
                      className={`word-feedback ${isWordAccepted ? 'accepted-feedback' : 'rejected-feedback'}`}
                    >
                      {isWordAccepted ? '✓ تم قبول الكلمة' : '✗ تم رفض الكلمة'}
                    </motion.div>
                  )}
                </motion.div>

                <motion.div
                  className="price-display"
                  initial={{ x: 50 }}
                  animate={{ x: 0 }}
                  transition={{ type: 'spring', stiffness: 150 }}
                  whileHover={{ scale: 1.01 }}
                >
                  <div className="price-label-container">
                    <h4 className="price-label">السعر المقترح</h4>
                    {isPriceCorrect !== null && (
                      <motion.span className={`price-status ${isPriceCorrect ? 'correct' : 'incorrect'}`}>
                        {isPriceCorrect ? '(صحيح)' : '(خطأ)'}
                      </motion.span>
                    )}
                  </div>
                  <div className="price-value">{suggestedPrice}</div>

                  {allLettersClicked && isPriceCorrect !== null && (
                    <motion.div
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ type: "spring", stiffness: 300 }}
                      className={`price-comparison-feedback ${isPriceCorrect ? 'correct-comparison' : 'incorrect-comparison'}`}
                    >
                      {isPriceCorrect ? '✓ السعر صحيح' : '✗ السعر خاطئ'}
                    </motion.div>
                  )}
                </motion.div>
              </div>

              {/* 🔥 زر النتيجة النهائية */}
              {isWordAccepted !== null && finalScore === null && (
                <motion.div
                  className="final-result-button-container"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.8 }}
                >
                  <motion.button
                    className="final-result-button"
                    onClick={showFinalResult}
                    disabled={isSaving}
                    whileHover={!isSaving ? { scale: 1.05, backgroundColor: "#1e40af" } : {}}
                    whileTap={!isSaving ? { scale: 0.95 } : {}}
                    style={isSaving ? { opacity: 0.7, cursor: 'not-allowed' } : {}}
                  >
                    {isSaving ? (
                      <>
                        <span className="button-icon">💾</span>
                        جاري حفظ النتيجة...
                      </>
                    ) : (
                      <>
                        <motion.span className="button-icon">🏆</motion.span>
                        النتيجة النهائية
                      </>
                    )}
                  </motion.button>
                </motion.div>
              )}

              {finalScore !== null && (
                <motion.div
                  initial={{ scale: 0, opacity: 0 }}
                  animate={{ scale: 1, opacity: 1 }}
                  transition={{ duration: 0.5 }}
                  className="final-score-container"
                >
                  <SuspenseScore
                    value={finalScore}
                    onDone={() => {
                      fireConfetti(3);
                    }}
                  />

                  <motion.button
                    className="back-to-players-button"
                    initial={{ y: 50, opacity: 0 }}
                    animate={{ y: 0, opacity: 1 }}
                    transition={{ delay: 2 }}
                    whileHover={{ scale: 1.1 }}
                    onClick={handleNextPlayer}
                  >
                    ↩ العودة لصفحة اللاعبين
                  </motion.button>
                </motion.div>
              )}
            </motion.div>
          </motion.div>
        </AnimatePresence>
      )}

      {selectedLetter && (
        <LetterDetailsModal
          isOpen={showLetterModal}
          onClose={() => setShowLetterModal(false)}
          letter={selectedLetter.letter}
          position={selectedLetter.position}
          price={selectedLetter.price}
          language={actualLanguage}
          getLetterImage={getLetterImage}
        />
      )}
    </div>
  );
};

export default PlayerEvaluationDisplay;