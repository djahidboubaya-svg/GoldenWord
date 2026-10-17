export interface LetterOrder {
  [key: string]: number;
}

export interface GameData {
  id: string;
  scrambled_letters: string;
  letter_images: string[];
  letter_order?: LetterOrder;
}

export interface Quote {
  id: string;
  text: string;
  language: string;
  category: string;
}