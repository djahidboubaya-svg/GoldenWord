import React from 'react';
import '../styles/styles.css';  // تأكد أن هذا المسار صحيح حسب بنية المشروع

interface ScrambledLettersDisplayProps {
  scrambled?: string;
}

const ScrambledLettersDisplay: React.FC<ScrambledLettersDisplayProps> = ({ scrambled }) => (
  <div className="letters-panel">
    <h2 className="panel-title">الحروف المخلوطة</h2>
    <div className="letters-display-container">
      <div className="letters-grid">
        {(scrambled || '').split('').map((letter, index) => (
          <div
            key={index}
            className="letter-tile"
            style={{
              animationDelay: `${index * 0.1}s`
            }}
          >
            {letter}
          </div>
        ))}
      </div>
    </div>
  </div>
);

export default ScrambledLettersDisplay;
