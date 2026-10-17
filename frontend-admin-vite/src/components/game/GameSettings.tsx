import { useState, useEffect } from 'react';
import './GameSettings.css';

interface GameSettingsProps {
  language: string;
  setLanguage: (lang: string) => void;
  ageGroup: string;
  setAgeGroup: (age: string) => void;
  quote: string;
  setQuote: (quote: string) => void;
  targetWord: string;
  setTargetWord: (word: string) => void;
  selectRandomQuote: () => void;
  startGame: () => void;
  isLoading: boolean;
}

const GameSettings: React.FC<GameSettingsProps> = ({
  language, setLanguage, ageGroup, setAgeGroup,
  quote, setQuote, targetWord, setTargetWord,
  selectRandomQuote, startGame, isLoading
}) => {
  const [showAddModal, setShowAddModal] = useState(false);
  const [showQuotePicker, setShowQuotePicker] = useState(false);
  const [newQuote, setNewQuote] = useState('');
  const [quoteList, setQuoteList] = useState<{ id: number; text: string }[]>([]);
  const [isSaving, setIsSaving] = useState(false);
 useEffect(() => {
    document.title = "حروف من ذهب - لوحة المنشط";
  }, []);

  const fetchQuotes = async () => {
    try {
      const res = await fetch(`http://localhost:5000/api/quotes?language=${language}`);
      const data = await res.json();
      setQuoteList(data);
    } catch (err) {
      console.error('Failed to load quotes:', err);
    }
  };

  const saveQuote = async (displayAfter = false) => {
    if (!newQuote.trim()) return;

    setIsSaving(true);
    try {
      const res = await fetch('http://localhost:5000/quote', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          quote: newQuote,
          language,
          age_group: ageGroup,
          difficulty: 1
        }),
      });

      if (res.ok) {
        if (displayAfter) setQuote(newQuote);
        setNewQuote('');
        setShowAddModal(false);
        await fetchQuotes();
      }
    } catch (err) {
      console.error('Error saving quote:', err);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="game-settings-container">
      <div className="settings-card">
        <div className="card-header">
          <h1 className="card-title">إعدادات اللعبة التعليمية</h1>
          <p className="card-subtitle">قم بتخصيص إعدادات الجلسة التعليمية حسب احتياجاتك</p>
        </div>

        <div className="card-body">
          <div className="settings-grid">
            <div className="form-group">
              <label className="form-label">اللغة</label>
              <div className="select-wrapper">
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="form-select"
                >
                  <option value="ar">العربية</option>
                  <option value="en">English</option>
                  <option value="fr">Français</option>
                </select>
                <div className="select-arrow">⌄</div>
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">الفئة العمرية</label>
              <div className="select-wrapper">
                <select
                  value={ageGroup}
                  onChange={(e) => setAgeGroup(e.target.value)}
                  className="form-select"
                >
                  <option value="kids">أطفال (6-12 سنة)</option>
                  <option value="adults">كبار (13+ سنة)</option>
                </select>
                <div className="select-arrow">⌄</div>
              </div>
            </div>
          </div>

          <div className="form-group">
            <div className="form-header">
              <label className="form-label">المقولة الحالية</label>
              <div className="character-count">{quote.length}/200</div>
            </div>
            <div className="textarea-container">
              <textarea
                value={quote}
                onChange={(e) => setQuote(e.target.value)}
                className="form-textarea"
                placeholder="أدخل مقولة اللعبة هنا..."
                maxLength={200}
                rows={3}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">الكلمة المستهدفة</label>
            <input
              type="text"
              value={targetWord}
              onChange={(e) => setTargetWord(e.target.value)}
              className="form-input"
              placeholder="أدخل الكلمة المستهدفة هنا"
            />
          </div>

          <div className="action-buttons">
            <button
              onClick={selectRandomQuote}
              className="btn btn-secondary"
            >
              <span className="btn-icon">🔄</span>
              اختيار عشوائي
            </button>
            <button
              onClick={() => {
                fetchQuotes();
                setShowQuotePicker(true);
              }}
              className="btn btn-secondary"
            >
              <span className="btn-icon">📋</span>
              اختيار مقولة
            </button>
            <button
              onClick={() => setShowAddModal(true)}
              className="btn btn-primary"
            >
              <span className="btn-icon">➕</span>
              إضافة مقولة
            </button>
          </div>

          <button
            onClick={startGame}
            disabled={isLoading || !quote || !targetWord}
            className={`start-game-btn ${isLoading ? 'loading' : ''}`}
          >
            {isLoading ? (
              <>
                <span className="spinner"></span>
                جاري التحميل...
              </>
            ) : (
              'بدء الجلسة التعليمية'
            )}
          </button>
        </div>
      </div>

      {/* Modal for Adding New Quote */}
      {showAddModal && (
        <div className="modal-overlay">
          <div className="modal-content">
            <div className="modal-header">
              <h3>إضافة مقولة جديدة</h3>
              <button
                onClick={() => setShowAddModal(false)}
                className="modal-close-btn"
                aria-label="إغلاق"
              >
                &times;
              </button>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label className="form-label">المقولة</label>
                <textarea
                  value={newQuote}
                  onChange={(e) => setNewQuote(e.target.value)}
                  className="form-textarea"
                  placeholder="اكتب المقولة هنا..."
                  rows={4}
                  maxLength={200}
                />
              </div>
            </div>
            <div className="modal-footer">
              <button
                onClick={() => setShowAddModal(false)}
                className="btn btn-outline"
              >
                إلغاء
              </button>
              <button
                onClick={() => saveQuote(false)}
                disabled={isSaving || !newQuote.trim()}
                className="btn btn-secondary"
              >
                {isSaving ? 'جاري الحفظ...' : 'حفظ'}
              </button>
              <button
                onClick={() => saveQuote(true)}
                disabled={isSaving || !newQuote.trim()}
                className="btn btn-primary"
              >
                {isSaving ? 'جاري الحفظ...' : 'حفظ وعرض'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal for Quote Picker */}
      {showQuotePicker && (
        <div className="modal-overlay">
          <div className="modal-content">
            <div className="modal-header">
              <h3>اختر مقولة</h3>
              <div className="modal-subheader">
                <span>اللغة: {language === 'ar' ? 'العربية' : language === 'en' ? 'الإنجليزية' : 'الفرنسية'}</span>
                <button
                  onClick={() => setShowQuotePicker(false)}
                  className="modal-close-btn"
                  aria-label="إغلاق"
                >
                  &times;
                </button>
              </div>
            </div>
            <div className="modal-body quote-list-container">
              {quoteList.length > 0 ? (
                <div className="quote-list">
                  {quoteList.map((q) => (
                    <div
                      key={q.id}
                      className={`quote-item ${quote === q.text ? 'selected' : ''}`}
                      onClick={() => {
                        setQuote(q.text);
                        setShowQuotePicker(false);
                      }}
                    >
                      <div className="quote-text">{q.text}</div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="empty-state">
                  <div className="empty-icon">📄</div>
                  <p>لا توجد مقولات متاحة</p>
                  <button
                    onClick={() => setShowAddModal(true)}
                    className="btn btn-primary"
                  >
                    إضافة مقولة جديدة
                  </button>
                </div>
              )}
            </div>
            <div className="modal-footer">
              <button
                onClick={() => setShowQuotePicker(false)}
                className="btn btn-outline"
              >
                إغلاق
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default GameSettings;