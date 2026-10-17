import React, { useState } from 'react';

interface RegistrationFormProps {
  onSubmit: (name: string) => void;
}

export const RegistrationForm: React.FC<RegistrationFormProps> = ({ onSubmit }) => {
  const [name, setName] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(name);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="text"
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="أدخل اسمك"
        required
      />
      <button type="submit">تسجيل</button>
    </form>
  );
};