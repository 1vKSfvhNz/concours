export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;
export const APP_NAME = 'Quiz Platform';
export const TOKEN_KEY = 'token';
export const USER_KEY = 'user';

export const PAYMENT_METHODS = {
  CARD: 'card',
  ORANGE_MONEY: 'orange_money',
  MOOV_MONEY: 'moov_money',
  WAVE: 'wave'
} as const;

export type PaymentMethod = typeof PAYMENT_METHODS[keyof typeof PAYMENT_METHODS];