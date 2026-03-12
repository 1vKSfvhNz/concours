export interface User {
  id: number;
  email: string;
  username?: string | null;
  full_name?: string | null;
  is_active: boolean;
  is_superuser: boolean;
  
  // Champs de paiement - CORRIGÉS
  current_subscription_id?: number | null;
  stripe_customer_id?: string | null;
  orange_money_number?: string | null;
  moov_money_number?: string | null;
  payment_preferences: Record<string, any>;
  billing_address: Record<string, any>;
  credits: number;
  
  // Dates
  created_at: string;
  updated_at?: string | null;
  
  // Champs calculés
  has_active_subscription: boolean;
  subscription_end_date?: string | null;
  days_remaining_subscription?: number | null;
}

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  token: string | null;
  loading: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user_id: number;
  username: string;
  email: string;
  full_name?: string | null;
  is_admin?: boolean;
}

export interface LoginForm {
  email: string;
  code: string;
  device_name: string;
}

export interface RegisterForm {
  email: string;
  username?: string | null;
  full_name?: string | null;
  login_code: string; // Code temporaire
}

export interface VerifyRegistrationForm {
  email: string;
  code: string;
}

export interface ResendCodeRequest {
  email: string;
}

export interface PasswordResetRequestResponse {
  success: boolean;
  message: string;
  email: string;
  attempts_remaining: number;
}

export interface PasswordResetResponse {
  success: boolean;
  message: string;
}

export interface ResendCodeResponse {
  success: boolean;
  message: string;
  email: string;
  attempts_remaining?: number;
}

export interface CodeResetRequest {
  email: string;
}

export interface CodeResetConfirm {
  token: string;
  new_code: string; // Code à 6 chiffres
}

export interface CodeChange {
  current_code: string;
  new_code: string; // Code à 6 chiffres
}

export interface ApiError {
  detail: string;
  status?: number;
  code?: string;
}

export interface RegistrationRequest {
  email: string;
  username?: string | null;
  full_name?: string | null;
  login_code: string;
}

export interface Device {
  id: string;
  name: string;
}