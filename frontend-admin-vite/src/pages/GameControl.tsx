import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { toast, ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import ScrambledLettersDisplay from '../components/game/ScrambledLettersDisplay';

interface LetterOrder {
  [key: string]: number;
}

interface Quote {
  id: string;
  text: string;
  language: string;
  category: string;
}

interface Answer {
  player_name: string;
  submitted_word: string;
  suggested_price: number;
  calculated_price: number;
  final_score: number;
  scrambled_word: string;
  scrambled_letters: string;
  language: string;
}

interface Room {
  room_code: string;
  room_name: string;
  language: string;
}

const safeSplit = (str: string | undefined, delimiter: string = ' '): string[] => {
  return (str || '').split(delimiter).filter(word => word.trim() !== '');
};

const GameControl: React.FC = () => {
  // States
  const [language, setLanguage] = useState<string>('ar');
  const [ageGroup, setAgeGroup] = useState<string>('kids');
  const [quote, setQuote] = useState<string>('');
  const [targetWord, setTargetWord] = useState<string>('');
  const [scrambled, setScrambled] = useState<string>('');
  const [, setLetterOrder] = useState<LetterOrder>({});
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [quotes, setQuotes] = useState<Quote[]>([]);
  const [showQuotePicker, setShowQuotePicker] = useState<boolean>(false);
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [showTargetWordModal, setShowTargetWordModal] = useState<boolean>(false);
  const [tempTargetWord, setTempTargetWord] = useState<string>('');
  const [roomCode, setRoomCode] = useState<string>('');
  const [availableRooms, setAvailableRooms] = useState<Room[]>([]);
  const [selectedRoomCode, setSelectedRoomCode] = useState<string>('');
  const [answers, setAnswers] = useState<Answer[]>([]);
  const [showCreateRoomModal, setShowCreateRoomModal] = useState<boolean>(false);
  const [roomName, setRoomName] = useState<string>('');
  const [newQuoteText, setNewQuoteText] = useState<string>('');
  const [newQuoteLanguage, setNewQuoteLanguage] = useState<string>('ar');
  const [newQuoteCategory, setNewQuoteCategory] = useState<string>('');
  const [newQuoteAgeGroup, setNewQuoteAgeGroup] = useState<string>('kids');

  // Helper functions
  const scrambleWord = (word: string): string => {
    const letters = safeSplit(word);
    for (let i = letters.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [letters[i], letters[j]] = [letters[j], letters[i]];
    }
    return letters.join('');
  };

  const startMultiplayerGame = async () => {
    if (!quote.trim() || !targetWord.trim()) {
      toast.warning('الرجاء إدخال المقولة والكلمة المستهدفة');
      return;
    }

    if (!roomName.trim()) {
      toast.warning('الرجاء إدخال اسم للغرفة');
      return;
    }

    try {
      setIsLoading(true);
      const scrambledLetters = scrambleWord(targetWord);

      // ✅ 1. أولاً: حفظ اللعبة في جدول Games
      console.log('🎮 جاري حفظ اللعبة في قاعدة البيانات...');
      const gameResponse = await axios.post('http://localhost:5000/api/games', {
        language,
        quote,
        target_word: targetWord,
        age_group: ageGroup,
      });

      const gameId = gameResponse.data?.id;
      console.log(`✅ تم حفظ اللعبة بنجاح - ID: ${gameId}`);

      // ✅ 2. ثانياً: حفظ الغرفة في جدول Rooms
      console.log('🏠 جاري إنشاء الغرفة...');
      const roomResponse = await axios.post('http://localhost:5000/api/multiplayer/create', {
        language,
        quote,
        target_word: targetWord,
        age_group: ageGroup,
        scrambled_letters: scrambledLetters,
        room_name: roomName,
        game_id: gameId  // ⬅️ إرسال game_id لربط الغرفة باللعبة
      }, {
        withCredentials: true,
        headers: { 'Content-Type': 'application/json' }
      });

      // ✅ 3. تحديث الحالات
      setScrambled(roomResponse.data?.scrambled_letters || scrambledLetters);
      setLetterOrder(roomResponse.data?.letter_order || {});
      setRoomCode(roomResponse.data?.room_code || '');
      setRoomName('');

      toast.success(`✅ تم إنشاء اللعبة والغرفة بنجاح - كود الغرفة: ${roomResponse.data?.room_code || ''}`);

      console.log('🎉 تمت العملية بنجاح: حفظ اللعبة + إنشاء الغرفة');

    } catch (error) {
      console.error('❌ فشل في إنشاء اللعبة والغرفة:', error);
      toast.error('فشل في إنشاء اللعبة والغرفة');
    } finally {
      setIsLoading(false);
      setShowCreateRoomModal(false);
    }
  };

  const startGame = () => {
    if (!scrambled) {
      toast.info('اختر غرفة أولاً');
      return;
    }

    try {
      setIsLoading(true);
      const gameWindow = window.open(
        `http://localhost:5000/display?scrambled=${encodeURIComponent(
          scrambled
        )}&quote=${encodeURIComponent(
          quote
        )}&language=${language}&target=${encodeURIComponent(targetWord)}`,
        'gameDisplay',
        'width=1400,height=900,fullscreen=yes'
      );

      if (!gameWindow) throw new Error('تم حجب النافذة المنبثقة');
    } catch (error) {
      toast.error('فشل في بدء جلسة اللعبة');
    } finally {
      setIsLoading(false);
    }
  };

  const selectRandomQuote = () => {
    if (!quotes.length) {
      toast.warning('لا توجد مقولات متاحة للغة المختارة');
      return;
    }

    const randomIndex = Math.floor(Math.random() * quotes.length);
    const selectedQuote = quotes[randomIndex] || {};

    if (!selectedQuote.text) {
      toast.error('المقولة المختارة فارغة');
      return;
    }

    setQuote(selectedQuote.text);

    const words = selectedQuote.text.split(' ').filter(word =>
      word.trim() !== '' && word.length > 2
    );

    if (words.length === 0) {
      toast.error('لا توجد كلمات مناسبة في المقولة');
      return;
    }

    const randomWord = words[Math.floor(Math.random() * words.length)];
    const cleanWord = randomWord.replace(/[.,!?;:""'']/g, '');

    if (cleanWord.length < 2) {
      selectRandomQuote();
      return;
    }

    setTargetWord(cleanWord);
    setTempTargetWord(cleanWord);
    toast.success(`تم اختيار مقولة ${language === 'ar' ? 'عربية' : language === 'fr' ? 'فرنسية' : 'إنجليزية'}`);
  };

  const fetchAvailableRooms = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/rooms');
      setAvailableRooms(response.data || []);
    } catch (error) {
      toast.error('فشل في تحميل الغرف');
    }
  };

  const fetchQuotes = async () => {
    try {
      const response = await axios.get(`http://localhost:5000/api/quotes?language=${language}`);
      setQuotes(response.data || []);
    } catch (error) {
      toast.error('فشل في جلب المقولات');
    }
  };

  const handleQuoteSelect = (selectedQuote: Quote) => {
    if (!selectedQuote?.text) {
      toast.error('المقولة المختارة فارغة');
      return;
    }

    setQuote(selectedQuote.text);
    setShowQuotePicker(false);
    setShowTargetWordModal(true);

    const words = selectedQuote.text.split(' ').filter(word =>
      word.trim() !== '' && word.length > 2
    );

    const randomWord = words.length > 0
      ? words[Math.floor(Math.random() * words.length)].replace(/[.,!?;:""'']/g, '')
      : '';

    setTempTargetWord(randomWord);
  };

  const handleSaveTargetWord = () => {
    setTargetWord(tempTargetWord);
    setShowTargetWordModal(false);
    toast.success('تم حفظ الكلمة المستهدفة');
  };

  // Effects
  useEffect(() => {
    fetchQuotes();
    fetchAvailableRooms();
  }, [language]);

  useEffect(() => {
    const interval = setInterval(() => {
      if (!document.hidden) fetchAvailableRooms();
    }, 15000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (!selectedRoomCode) return;

    (async () => {
      try {
        const res = await fetch(`http://localhost:5000/api/rooms/${selectedRoomCode}/game`);
        const data = await res.json();

        setQuote(data.quote);
        setTargetWord(data.target_word);
        setScrambled(data.scrambled_letters);
      } catch (err) {
        console.error('❌ خطأ في جلب بيانات الغرفة:', err);
        toast.error('تعذر تحميل بيانات الغرفة');
      }
    })();

    // جلب الإجابات كل 15 ثانية فقط عند نشاط التبويب لتقليل استهلاك قاعدة البيانات
    const fetchRoomAnswers = async () => {
      if (document.hidden) return;
      try {
        const res = await axios.get(`http://localhost:5000/api/rooms/${selectedRoomCode}/answers`);
        setAnswers(res.data || []);
      } catch (err) {
        console.error('فشل في تحميل الإجابات:', err);
      }
    };

    fetchRoomAnswers();
    const interval = setInterval(fetchRoomAnswers, 15000);
    return () => clearInterval(interval);
  }, [selectedRoomCode]);

  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      height: '100vh',
      width: '100vw',
      overflow: 'hidden',
      backgroundColor: '#f5f7fa',
      fontFamily: 'Arial, sans-serif'
    }}>
      {/* Header */}
      <header style={{
        padding: '15px 25px',
        backgroundColor: '#2c3e50',
        color: 'white',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexShrink: 0,
        boxShadow: '0 2px 5px rgba(0,0,0,0.2)'
      }}>
        <h1 style={{ margin: 0, fontSize: '22px' }}>لوحة تحكم المنشط</h1>
        <div style={{
          padding: '8px 15px',
          backgroundColor: '#34495e',
          borderRadius: '20px',
          fontWeight: 'bold',
          fontSize: '16px'
        }}>
          {language === 'ar' ? 'عربية' : language === 'fr' ? 'فرنسية' : 'إنجليزية'}
        </div>
      </header>

      {/* Main Content */}
      <div style={{
        display: 'flex',
        flex: 1,
        overflow: 'hidden',
        padding: '15px',
        gap: '15px'
      }}>
        {/* Left Panel - Game Display */}
        <div style={{
          width: '30%',
          minWidth: '350px',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden'
        }}>
          <div style={{
            backgroundColor: 'white',
            borderRadius: '8px',
            padding: '20px',
            height: '100%',
            boxShadow: '0 2px 6px rgba(0,0,0,0.1)',
            display: 'flex',
            flexDirection: 'column',
            overflow: 'auto'
          }}>
            <h2 style={{
              margin: '0 0 15px 0',
              color: '#2c3e50',
              paddingBottom: '10px',
              borderBottom: '1px solid #eee',
              fontSize: '20px'
            }}>عرض اللعبة</h2>

            <div style={{ flex: 1, minHeight: '150px' }}>
              <ScrambledLettersDisplay scrambled={scrambled} />
            </div>

            {answers.length > 0 && (
              <div style={{
                marginTop: '20px',
                padding: '15px',
                backgroundColor: '#f8f9fa',
                borderRadius: '8px',
                border: '1px solid #eaeaea'
              }}>
                <h3 style={{
                  margin: '0 0 15px 0',
                  color: '#2c3e50',
                  fontSize: '18px'
                }}>إحصائيات اللاعبين</h3>

                <div style={{
                  display: 'grid',
                  gridTemplateColumns: '1fr 1fr',
                  gap: '15px',
                  marginBottom: '15px'
                }}>
                  <div>
                    <p style={{ margin: '5px 0', color: '#555', fontSize: '16px' }}>
                      <strong>عدد اللاعبين:</strong>
                    </p>
                    <p style={{ margin: 0, color: '#000', fontSize: '16px', fontWeight: 'bold' }}>
                      {answers.length}
                    </p>
                  </div>
                  <div>
                    <p style={{ margin: '5px 0', color: '#555', fontSize: '16px' }}>
                      <strong>أول لاعب:</strong>
                    </p>
                    <p style={{ margin: 0, color: '#000', fontSize: '16px' }}>
                      {answers[0]?.player_name || 'لا يوجد'}
                    </p>
                  </div>
                </div>

                <div style={{
                  padding: '10px',
                  backgroundColor: '#e8f4fd',
                  borderRadius: '6px',
                  textAlign: 'center'
                }}>
                  <p style={{ margin: 0, color: '#2c3e50', fontSize: '14px' }}>
                    استخدم صفحة العرض للجمهور لمشاهدة جميع اللاعبين وتفاصيلهم
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Center Panel - Game Settings */}
        <div style={{
          flex: 1,
          minWidth: '450px',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden'
        }}>
          <div style={{
            backgroundColor: 'white',
            borderRadius: '8px',
            padding: '20px',
            marginBottom: '15px',
            boxShadow: '0 2px 6px rgba(0,0,0,0.1)',
            overflow: 'auto',
            flex: 1
          }}>
            <h2 style={{
              margin: '0 0 15px 0',
              color: '#2c3e50',
              paddingBottom: '10px',
              borderBottom: '1px solid #eee',
              fontSize: '20px'
            }}>إعدادات اللعبة</h2>

            <div style={{ marginBottom: '20px' }}>
              <label style={{
                display: 'block',
                marginBottom: '10px',
                color: '#333',
                fontWeight: 'bold',
                fontSize: '16px'
              }}>اللغة:</label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  color: '#333',
                  backgroundColor: 'white',
                  fontSize: '16px',
                  cursor: 'pointer'
                }}
              >
                <option value="ar">العربية</option>
                <option value="fr">الفرنسية</option>
                <option value="en">الإنجليزية</option>
              </select>
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{
                display: 'block',
                marginBottom: '10px',
                color: '#333',
                fontWeight: 'bold',
                fontSize: '16px'
              }}>الفئة العمرية:</label>
              <select
                value={ageGroup}
                onChange={(e) => setAgeGroup(e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  color: '#333',
                  backgroundColor: 'white',
                  fontSize: '16px',
                  cursor: 'pointer'
                }}
              >
                <option value="kids">الأطفال</option>
                <option value="adults">الكبار</option>
              </select>
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{
                display: 'block',
                marginBottom: '10px',
                color: '#333',
                fontWeight: 'bold',
                fontSize: '16px'
              }}>المقولة:</label>
              <textarea
                value={quote}
                onChange={(e) => setQuote(e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  minHeight: '120px',
                  color: '#333',
                  backgroundColor: 'white',
                  fontSize: '16px',
                  resize: 'vertical'
                }}
              />
            </div>

            <div style={{ marginBottom: '25px' }}>
              <label style={{
                display: 'block',
                marginBottom: '10px',
                color: '#333',
                fontWeight: 'bold',
                fontSize: '16px'
              }}>الكلمة المستهدفة:</label>
              <input
                type="text"
                value={targetWord}
                onChange={(e) => setTargetWord(e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  color: '#333',
                  backgroundColor: 'white',
                  fontSize: '16px'
                }}
              />
            </div>

            <div style={{
              display: 'flex',
              gap: '15px',
              marginBottom: '20px'
            }}>
              <button
                onClick={selectRandomQuote}
                style={{
                  padding: '15px',
                  backgroundColor: '#3498db',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  flex: 1,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '10px',
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#2980b9'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = '#3498db'}
              >
                <span>🔄</span>
                <span>اختيار عشوائي</span>
              </button>

              <button
                onClick={() => {
                  fetchQuotes();
                  setShowQuotePicker(true);
                }}
                style={{
                  padding: '15px',
                  backgroundColor: '#9b59b6',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  flex: 1,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '10px',
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#8e44ad'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = '#9b59b6'}
              >
                <span>📋</span>
                <span>اختيار مقولة</span>
              </button>
            </div>

            <div style={{ display: 'flex', gap: '15px' }}>
              <button
                onClick={startGame}
                disabled={isLoading}
                style={{
                  padding: '15px',
                  backgroundColor: isLoading ? '#95a5a6' : '#2ecc71',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: isLoading ? 'not-allowed' : 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#27ae60')}
                onMouseOut={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#2ecc71')}
              >
                {isLoading ? 'جاري التحميل...' : 'بدء اللعبة'}
              </button>

              <button
                onClick={() => setShowAddModal(true)}
                style={{
                  padding: '15px',
                  backgroundColor: '#e74c3c',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '10px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#c0392b'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = '#e74c3c'}
              >
                <span>➕</span>
                <span>إضافة مقولة</span>
              </button>
            </div>
          </div>

          <div style={{
            backgroundColor: 'white',
            borderRadius: '8px',
            padding: '20px',
            boxShadow: '0 2px 6px rgba(0,0,0,0.1)',
            overflow: 'auto',
            flex: 1
          }}>
            <h2 style={{
              margin: '0 0 15px 0',
              color: '#2c3e50',
              paddingBottom: '10px',
              borderBottom: '1px solid #eee',
              fontSize: '20px'
            }}>
              اللعبة الجماعية
            </h2>

            <button
              onClick={() => setShowCreateRoomModal(true)}
              disabled={isLoading}
              style={{
                padding: '15px',
                backgroundColor: isLoading ? '#95a5a6' : '#e67e22',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: isLoading ? 'not-allowed' : 'pointer',
                width: '100%',
                marginBottom: '20px',
                fontWeight: 'bold',
                fontSize: '16px',
                transition: 'background-color 0.2s'
              }}
              onMouseOver={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#d35400')}
              onMouseOut={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#e67e22')}
            >
              إنشاء غرفة جديدة
            </button>

            <button
              onClick={() => window.open('/admin', '_blank')}
              style={{
                padding: '15px',
                backgroundColor: '#9b59b6',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
                width: '100%',
                marginBottom: '20px',
                fontWeight: 'bold',
                fontSize: '16px',
                transition: 'all 0.3s ease',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '10px',
                boxShadow: '0 4px 6px rgba(155, 89, 182, 0.3)'
              }}
              onMouseOver={(e) => {
                e.currentTarget.style.backgroundColor = '#8e44ad';
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 6px 8px rgba(155, 89, 182, 0.4)';
              }}
              onMouseOut={(e) => {
                e.currentTarget.style.backgroundColor = '#9b59b6';
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 6px rgba(155, 89, 182, 0.3)';
              }}
              onMouseDown={(e) => e.currentTarget.style.transform = 'translateY(0)'}
              title="فتح لوحة إدارة قاعدة البيانات"
            >
              <span>🗃️</span>
              إدارة قاعدة البيانات
            </button>

            {roomCode && (
              <div style={{
                padding: '15px',
                backgroundColor: '#f8f9fa',
                borderRadius: '8px',
                marginBottom: '20px',
                border: '1px solid #eaeaea'
              }}>
                <h3 style={{
                  margin: '0 0 15px 0',
                  color: '#2c3e50',
                  fontSize: '18px'
                }}>معلومات الغرفة</h3>
                <p style={{ margin: '10px 0', color: '#000', fontSize: '16px' }}>
                  <strong style={{ color: '#000' }}>كود الغرفة:</strong>
                  <span style={{ fontWeight: 'bold', marginRight: '8px' }}>{roomCode}</span>
                </p>
                <p style={{ margin: '10px 0', color: '#000', fontSize: '16px' }}>
                  <strong style={{ color: '#000' }}>اللغة:</strong>
                  <span style={{ marginRight: '8px' }}>{language === 'ar' ? 'عربية' : language === 'fr' ? 'فرنسية' : 'إنجليزية'}</span>
                </p>
                <p style={{
                  color: '#7f8c8d',
                  fontSize: '14px',
                  margin: '15px 0 0 0',
                  fontStyle: 'italic'
                }}>
                  شارك هذا الكود مع اللاعبين للانضمام
                </p>
              </div>
            )}

            <div style={{ marginBottom: '20px' }}>
              <label style={{
                display: 'block',
                marginBottom: '10px',
                color: '#333',
                fontWeight: 'bold',
                fontSize: '16px'
              }}>الغرف المتاحة:</label>
              <select
                value={selectedRoomCode}
                onChange={(e) => setSelectedRoomCode(e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  color: '#333',
                  backgroundColor: 'white',
                  fontSize: '16px',
                  cursor: 'pointer'
                }}
              >
                <option value="">-- اختر غرفة --</option>
                {Array.isArray(availableRooms) && availableRooms.map((room) => {
                  const roomData = typeof room === 'string'
                    ? { room_code: room, room_name: `غرفة ${room}`, language: 'ar' }
                    : room;

                  return (
                    <option key={roomData.room_code} value={roomData.room_code}>
                      {roomData.room_name || 'بدون اسم'} - {roomData.room_code}
                      ({roomData.language === 'ar' ? 'عربية' : roomData.language === 'fr' ? 'فرنسية' : 'إنجليزية'})
                    </option>
                  );
                })}
              </select>
            </div>

            {selectedRoomCode && answers.length > 0 && (
              <div style={{ marginBottom: '20px' }}>
                <h3 style={{
                  color: '#2c3e50',
                  marginBottom: '15px',
                  fontSize: '18px'
                }}>اللاعبون المشاركون ({answers.length})</h3>

                <button
                  onClick={() => window.open(`/players-gallery?room=${selectedRoomCode}`, '_blank', 'width=1200,height=800')}
                  style={{
                    padding: '12px 20px',
                    backgroundColor: '#9b59b6',
                    color: 'white',
                    border: 'none',
                    borderRadius: '8px',
                    cursor: 'pointer',
                    width: '100%',
                    fontWeight: 'bold',
                    fontSize: '16px',
                    marginBottom: '15px',
                    transition: 'all 0.3s ease'
                  }}
                  onMouseOver={(e) => {
                    e.currentTarget.style.backgroundColor = '#8e44ad';
                    e.currentTarget.style.transform = 'translateY(-2px)';
                  }}
                  onMouseOut={(e) => {
                    e.currentTarget.style.backgroundColor = '#9b59b6';
                    e.currentTarget.style.transform = 'translateY(0)';
                  }}
                >
                  🎮 فتح صفحة العرض للجمهور
                </button>

                <div style={{
                  padding: '15px',
                  backgroundColor: '#f8f9fa',
                  borderRadius: '8px',
                  border: '1px solid #eaeaea'
                }}>
                  <p style={{ margin: '0 0 10px 0', color: '#2c3e50', fontWeight: 'bold' }}>
                    ملخص المشاركين:
                  </p>
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    fontSize: '14px',
                    color: '#555'
                  }}>
                    <span>اللاعبين: {answers.length}</span>
                    <span>أول مشارك: {answers[0]?.player_name || 'لا يوجد'}</span>
                    <span>آخر مشارك: {answers[answers.length - 1]?.player_name || 'لا يوجد'}</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* نافذة اختيار المقولة */}
      {showQuotePicker && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          zIndex: 1000
        }}>
          <div style={{
            backgroundColor: 'white',
            padding: '25px',
            borderRadius: '8px',
            width: '85%',
            maxWidth: '1000px',
            maxHeight: '85vh',
            overflow: 'auto',
            boxShadow: '0 5px 15px rgba(0,0,0,0.3)'
          }}>
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: '20px',
              position: 'sticky',
              top: 0,
              backgroundColor: 'white',
              paddingBottom: '15px',
              zIndex: 1
            }}>
              <h2 style={{
                margin: 0,
                color: '#2c3e50',
                fontSize: '20px'
              }}>اختر مقولة</h2>
              <button
                onClick={() => setShowQuotePicker(false)}
                style={{
                  padding: '10px 20px',
                  backgroundColor: '#e74c3c',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#c0392b'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = '#e74c3c'}
              >
                إغلاق
              </button>
            </div>

            {quotes.length > 0 ? (
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))',
                gap: '15px',
                marginBottom: '20px'
              }}>
                {quotes.map((quoteItem) => (
                  <div
                    key={quoteItem.id}
                    className={`p-4 border border-gray-200 rounded-lg cursor-pointer transition-all ${
                      quote === quoteItem.text ? 'bg-blue-50' : 'bg-white'
                    } custom-hover`}
                    onClick={() => handleQuoteSelect(quoteItem)}
                  >
                    <p
                      className="m-0 text-base leading-relaxed"
                      style={{ color: '#000000' }}
                    >
                      {quoteItem.text}
                    </p>
                    <p className="mt-2 text-sm text-gray-500">
                      {quoteItem.category} - {quoteItem.language === 'ar' ? 'عربية' : quoteItem.language === 'fr' ? 'فرنسية' : 'إنجليزية'}
                    </p>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                height: '200px',
                color: '#7f8c8d',
                fontSize: '16px'
              }}>
                <p>لا توجد مقولات متاحة</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* نافذة إدخال الكلمة المستهدفة */}
      {showTargetWordModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          zIndex: 1000
        }}>
          <div style={{
            backgroundColor: 'white',
            padding: '25px',
            borderRadius: '8px',
            width: '90%',
            maxWidth: '600px',
            boxShadow: '0 5px 15px rgba(0,0,0,0.3)'
          }}>
            <h2 style={{
              margin: '0 0 20px 0',
              color: '#2c3e50',
              textAlign: 'center',
              fontSize: '20px'
            }}>أدخل الكلمة المستهدفة</h2>
            <p style={{
              color: '#000',
              marginBottom: '20px',
              textAlign: 'center',
              fontSize: '16px'
            }}>المقولة المختارة: {quote}</p>

            <div style={{ marginBottom: '25px' }}>
              <label style={{
                display: 'block',
                marginBottom: '10px',
                color: '#333',
                fontWeight: 'bold',
                fontSize: '16px'
              }}>الكلمة المستهدفة:</label>
              <input
                type="text"
                value={tempTargetWord}
                onChange={(e) => setTempTargetWord(e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  color: '#333',
                  backgroundColor: 'white',
                  fontSize: '16px'
                }}
              />
            </div>

            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              gap: '15px'
            }}>
              <button
                onClick={handleSaveTargetWord}
                style={{
                  padding: '15px',
                  backgroundColor: '#2ecc71',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#27ae60'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = '#2ecc71'}
              >
                حفظ وعرض
              </button>
              <button
                onClick={() => {
                  setShowTargetWordModal(false);
                  setTempTargetWord('');
                }}
                style={{
                  padding: '15px',
                  backgroundColor: '#e74c3c',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#c0392b'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = '#e74c3c'}
              >
                إلغاء
              </button>
            </div>
          </div>
        </div>
      )}

      {/* نافذة إضافة مقولة جديدة */}
      {showAddModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          zIndex: 1000
        }}>
          <div style={{
            backgroundColor: 'white',
            padding: '25px',
            borderRadius: '12px',
            width: '90%',
            maxWidth: '600px',
            maxHeight: '85vh',
            boxShadow: '0 8px 25px rgba(0,0,0,0.3)',
            display: 'flex',
            flexDirection: 'column'
          }}>
            {/* الهيدر */}
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: '25px',
              paddingBottom: '15px',
              borderBottom: '2px solid #f0f0f0'
            }}>
              <h2 style={{
                margin: 0,
                color: '#2c3e50',
                fontSize: '22px',
                fontWeight: 'bold',
                fontFamily: 'Arial, sans-serif'
              }}>إضافة مقولة جديدة</h2>
              <button
                onClick={() => {
                  setShowAddModal(false);
                  setNewQuoteText('');
                  setNewQuoteCategory('');
                  setNewQuoteLanguage('ar');
                  setNewQuoteAgeGroup('kids');
                }}
                style={{
                  padding: '8px 12px',
                  backgroundColor: '#e74c3c',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  fontWeight: 'bold',
                  fontSize: '14px',
                  fontFamily: 'Arial, sans-serif',
                  transition: 'all 0.3s ease'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#c0392b'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = '#e74c3c'}
              >
                ✕ إغلاق
              </button>
            </div>

            {/* محتوى النموذج */}
            <div style={{
              flex: 1,
              overflowY: 'auto',
              marginBottom: '25px',
              paddingRight: '10px'
            }}>
              {/* نص المقولة */}
              <div style={{ marginBottom: '25px' }}>
                <label style={{
                  display: 'block',
                  marginBottom: '12px',
                  color: '#2c3e50',
                  fontWeight: 'bold',
                  fontSize: '16px',
                  fontFamily: 'Arial, sans-serif'
                }}>نص المقولة:</label>
                <textarea
                  rows={4}
                  value={newQuoteText}
                  onChange={(e) => setNewQuoteText(e.target.value)}
                  placeholder="أدخل نص المقولة هنا..."
                  style={{
                    width: '100%',
                    padding: '15px',
                    border: '2px solid #ddd',
                    borderRadius: '8px',
                    color: '#333',
                    backgroundColor: '#fafafa',
                    fontSize: '16px',
                    fontFamily: 'Arial, sans-serif',
                    resize: 'vertical',
                    transition: 'all 0.3s ease',
                    lineHeight: '1.5'
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = '#3498db';
                    e.target.style.backgroundColor = 'white';
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = '#ddd';
                    e.target.style.backgroundColor = '#fafafa';
                  }}
                />
              </div>

              {/* اللغة */}
              <div style={{ marginBottom: '25px' }}>
                <label style={{
                  display: 'block',
                  marginBottom: '12px',
                  color: '#2c3e50',
                  fontWeight: 'bold',
                  fontSize: '16px',
                  fontFamily: 'Arial, sans-serif'
                }}>اللغة:</label>
                <select
                  value={newQuoteLanguage}
                  onChange={(e) => setNewQuoteLanguage(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '15px',
                    border: '2px solid #ddd',
                    borderRadius: '8px',
                    color: '#333',
                    backgroundColor: '#fafafa',
                    fontSize: '16px',
                    fontFamily: 'Arial, sans-serif',
                    cursor: 'pointer',
                    transition: 'all 0.3s ease'
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = '#3498db';
                    e.target.style.backgroundColor = 'white';
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = '#ddd';
                    e.target.style.backgroundColor = '#fafafa';
                  }}
                >
                  <option value="ar">عربية</option>
                  <option value="fr">فرنسية</option>
                  <option value="en">إنجليزية</option>
                </select>
              </div>

              {/* الفئة */}
              <div style={{ marginBottom: '25px' }}>
                <label style={{
                  display: 'block',
                  marginBottom: '12px',
                  color: '#2c3e50',
                  fontWeight: 'bold',
                  fontSize: '16px',
                  fontFamily: 'Arial, sans-serif'
                }}>الفئة:</label>
                <input
                  type="text"
                  value={newQuoteCategory}
                  onChange={(e) => setNewQuoteCategory(e.target.value)}
                  placeholder="أدخل فئة المقولة (مثال: حكم، أقوال مأثورة، تحفيز...)"
                  style={{
                    width: '100%',
                    padding: '15px',
                    border: '2px solid #ddd',
                    borderRadius: '8px',
                    color: '#333',
                    backgroundColor: '#fafafa',
                    fontSize: '16px',
                    fontFamily: 'Arial, sans-serif',
                    transition: 'all 0.3s ease'
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = '#3498db';
                    e.target.style.backgroundColor = 'white';
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = '#ddd';
                    e.target.style.backgroundColor = '#fafafa';
                  }}
                />
              </div>

              {/* الفئة العمرية */}
              <div style={{ marginBottom: '15px' }}>
                <label style={{
                  display: 'block',
                  marginBottom: '12px',
                  color: '#2c3e50',
                  fontWeight: 'bold',
                  fontSize: '16px',
                  fontFamily: 'Arial, sans-serif'
                }}>الفئة العمرية:</label>
                <select
                  value={newQuoteAgeGroup}
                  onChange={(e) => setNewQuoteAgeGroup(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '15px',
                    border: '2px solid #ddd',
                    borderRadius: '8px',
                    color: '#333',
                    backgroundColor: '#fafafa',
                    fontSize: '16px',
                    fontFamily: 'Arial, sans-serif',
                    cursor: 'pointer',
                    transition: 'all 0.3s ease'
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = '#3498db';
                    e.target.style.backgroundColor = 'white';
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = '#ddd';
                    e.target.style.backgroundColor = '#fafafa';
                  }}
                >
                  <option value="kids">أطفال</option>
                  <option value="teens">مراهقين</option>
                  <option value="adults">كبار</option>
                </select>
              </div>
            </div>

            {/* الأزرار - ثابتة في الأسفل */}
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              gap: '15px',
              paddingTop: '20px',
              borderTop: '2px solid #f0f0f0',
              backgroundColor: 'white',
              position: 'sticky',
              bottom: 0
            }}>
              <button
                onClick={async () => {
                  if (!newQuoteText.trim()) {
                    toast.warning('الرجاء إدخال نص المقولة');
                    return;
                  }

                  try {
                    setIsLoading(true);
                    const response = await axios.post('http://localhost:5000/api/quotes', {
                      text: newQuoteText.trim(),
                      language: newQuoteLanguage,
                      category: newQuoteCategory.trim(),
                      age_group: newQuoteAgeGroup,
                      author: '',
                      is_active: true
                    }, {
                      withCredentials: true,
                      headers: {
                        'Content-Type': 'application/json'
                      }
                    });

                    if (response.status === 201) {
                      toast.success('تمت إضافة المقولة بنجاح');
                      setNewQuoteText('');
                      setNewQuoteCategory('');
                      setNewQuoteLanguage('ar');
                      setNewQuoteAgeGroup('kids');
                      setShowAddModal(false);
                      fetchQuotes();
                    }
                  } catch (error: any) {
                    console.error('Error adding quote:', error);
                    toast.error(error.response?.data?.error || 'فشل في إضافة المقولة');
                  } finally {
                    setIsLoading(false);
                  }
                }}
                disabled={isLoading}
                style={{
                  padding: '15px 25px',
                  backgroundColor: isLoading ? '#95a5a6' : '#2ecc71',
                  color: 'white',
                  border: 'none',
                  borderRadius: '8px',
                  cursor: isLoading ? 'not-allowed' : 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  fontFamily: 'Arial, sans-serif',
                  transition: 'all 0.3s ease',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px'
                }}
                onMouseOver={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#27ae60')}
                onMouseOut={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#2ecc71')}
              >
                {isLoading ? (
                  <>
                    <span>⏳</span>
                    جاري الحفظ...
                  </>
                ) : (
                  <>
                    <span>💾</span>
                    حفظ المقولة
                  </>
                )}
              </button>

              <button
                onClick={() => {
                  setShowAddModal(false);
                  setNewQuoteText('');
                  setNewQuoteCategory('');
                  setNewQuoteLanguage('ar');
                  setNewQuoteAgeGroup('kids');
                }}
                disabled={isLoading}
                style={{
                  padding: '15px 25px',
                  backgroundColor: '#e74c3c',
                  color: 'white',
                  border: 'none',
                  borderRadius: '8px',
                  cursor: isLoading ? 'not-allowed' : 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  fontFamily: 'Arial, sans-serif',
                  transition: 'all 0.3s ease',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px'
                }}
                onMouseOver={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#c0392b')}
                onMouseOut={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#e74c3c')}
              >
                <span>❌</span>
                إلغاء
              </button>
            </div>
          </div>
        </div>
      )}

      {/* نافذة إنشاء غرفة جديدة */}
      {showCreateRoomModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          zIndex: 1000
        }}>
          <div style={{
            backgroundColor: 'white',
            padding: '25px',
            borderRadius: '8px',
            width: '90%',
            maxWidth: '500px',
            boxShadow: '0 5px 15px rgba(0,0,0,0.3)'
          }}>
            <h2 style={{
              margin: '0 0 20px 0',
              color: '#2c3e50',
              textAlign: 'center',
              fontSize: '20px'
            }}>إنشاء غرفة جديدة</h2>

            <div style={{ marginBottom: '20px' }}>
              <label style={{
                display: 'block',
                marginBottom: '10px',
                color: '#333',
                fontWeight: 'bold',
                fontSize: '16px'
              }}>اسم الغرفة:</label>
              <input
                type="text"
                value={roomName}
                onChange={(e) => setRoomName(e.target.value)}
                placeholder="أدخل اسمًا للغرفة (مثال: غرفة الأسرة، غرفة الأصدقاء...)"
                style={{
                  width: '100%',
                  padding: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  color: '#333',
                  backgroundColor: 'white',
                  fontSize: '16px'
                }}
                onKeyPress={(e) => {
                  if (e.key === 'Enter') {
                    startMultiplayerGame();
                  }
                }}
              />
            </div>

            <div style={{
              padding: '15px',
              backgroundColor: '#f8f9fa',
              borderRadius: '6px',
              marginBottom: '20px',
              border: '1px solid #eaeaea'
            }}>
              <p style={{ margin: '0 0 10px 0', color: '#666', fontSize: '14px' }}>
                <strong>المقولة:</strong> {quote.substring(0, 50)}...
              </p>
              <p style={{ margin: '0 0 10px 0', color: '#666', fontSize: '14px' }}>
                <strong>الكلمة المستهدفة:</strong> {targetWord}
              </p>
              <p style={{ margin: 0, color: '#666', fontSize: '14px' }}>
                <strong>اللغة:</strong> {language === 'ar' ? 'عربية' : language === 'fr' ? 'فرنسية' : 'إنجليزية'}
              </p>
            </div>

            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              gap: '15px'
            }}>
              <button
                onClick={startMultiplayerGame}
                disabled={isLoading || !roomName.trim()}
                style={{
                  padding: '15px',
                  backgroundColor: isLoading || !roomName.trim() ? '#95a5a6' : '#2ecc71',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: isLoading || !roomName.trim() ? 'not-allowed' : 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => !isLoading && roomName.trim() && (e.currentTarget.style.backgroundColor = '#27ae60')}
                onMouseOut={(e) => !isLoading && roomName.trim() && (e.currentTarget.style.backgroundColor = '#2ecc71')}
              >
                {isLoading ? (
                  <>
                    <span style={{ marginLeft: '8px' }}>⏳</span>
                    جاري الإنشاء...
                  </>
                ) : (
                  <>
                    <span style={{ marginLeft: '8px' }}>✅</span>
                    إنشاء الغرفة
                  </>
                )}
              </button>

              <button
                onClick={() => {
                  setShowCreateRoomModal(false);
                  setRoomName('');
                }}
                disabled={isLoading}
                style={{
                  padding: '15px',
                  backgroundColor: '#e74c3c',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: isLoading ? 'not-allowed' : 'pointer',
                  flex: 1,
                  fontWeight: 'bold',
                  fontSize: '16px',
                  transition: 'background-color 0.2s'
                }}
                onMouseOver={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#c0392b')}
                onMouseOut={(e) => !isLoading && (e.currentTarget.style.backgroundColor = '#e74c3c')}
              >
                <span style={{ marginLeft: '8px' }}>❌</span>
                إلغاء
              </button>
            </div>

            <p style={{
              margin: '15px 0 0 0',
              color: '#7f8c8d',
              fontSize: '12px',
              textAlign: 'center',
              fontStyle: 'italic'
            }}>
              سيتم توليد كود الغرفة تلقائياً بعد الإنشاء
            </p>
          </div>
        </div>
      )}

      {/* نظام الإشعارات */}
      <ToastContainer
        position="top-left"
        autoClose={5000}
        hideProgressBar={false}
        newestOnTop={false}
        closeOnClick
        rtl={true}
        pauseOnFocusLoss
        draggable
        pauseOnHover
        theme="colored"
      />
    </div>
  );
};

export default GameControl;