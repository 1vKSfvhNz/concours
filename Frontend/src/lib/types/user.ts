export interface UserBase {
  email: string;
  username?: string;
  full_name?: string;
}

export interface UserResponse {
  id: number;
  email: string;
  username?: string;
  full_name?: string;
  is_active: boolean;
  is_superuser: boolean;
  
  // Champs de paiement
  current_subscription_id?: number;
  current_plan_id?: number;
  stripe_customer_id?: string;
  orange_money_number?: string;
  moov_money_number?: string;
  payment_preferences: Record<string, any>;
  billing_address: Record<string, any>;
  credits: number;
  
  // Dates
  created_at: string;
  updated_at?: string;
  
  // Champs calculés
  has_active_subscription: boolean;
  subscription_end_date?: string;
  days_remaining_subscription?: number;
}

export interface UserUpdateRequest {
  email?: string;
  username?: string;
  full_name?: string;
  current_plan_id?: number;
  orange_money_number?: string;
  moov_money_number?: string;
  payment_preferences?: Record<string, any>;
  billing_address?: Record<string, any>;
}

export interface UserStats {
  user_id: number;
  total_courses: number;
  completed_courses: number;
  exams_taken: number;
  average_score: number;
  total_study_time_minutes: number;
  active_days: number;
  badges: string[];
  global_rank?: number;
}

export interface UserCreditsUpdate {
  amount: number;
  reason: string;
  payment_reference?: string;
}

export interface UserPaymentInfo {
  saved_methods: Array<{
    id: string;
    type: string;
    lastFour?: string;
  }>;
  recent_payments: Array<{
    id: number;
    amount: number;
    date: string;
    status: string;
  }>;
  unpaid_invoices: number;
  total_spent: number;
  next_due_date?: string;
  subscription_history: Array<{
    plan_name: string;
    start_date: string;
    end_date?: string;
    status: string;
  }>;
}
