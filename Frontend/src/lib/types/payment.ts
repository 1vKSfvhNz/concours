// types/payment.ts
export enum PaymentStatusEnum {
  PENDING = "pending",
  COMPLETED = "completed",
  FAILED = "failed",
  REFUNDED = "refunded",
  CANCELED = "canceled"
}

export enum PaymentMethodEnum {
  CARD = "card",
  ORANGE_MONEY = "orange_money",
  MOOV_MONEY = "moov_money",
  WAVE = "wave"
}

export enum PlanTypeEnum {
  FREE = "free",
  BASIC = "basic",
  PREMIUM = "premium",
  CUSTOM = "custom"
}

export enum TransactionTypeEnum {
  SUBSCRIPTION = "subscription",
  RENEWAL = "renewal",
  UPGRADE = "upgrade",
  DOWNGRADE = "downgrade",
  ONE_TIME = "one_time",
  REFUND = "refund"
}

export enum CurrencyEnum {
  XOF = "XOF"
}

export interface PlanBase {
  name: string;
  description?: string;
  max_devices: number;
  plan_type: PlanTypeEnum;
  price: number;
  currency: CurrencyEnum;
  billing_period: string;
  billing_cycle_days: number;
  max_questions: number;
  max_concurrent_tests: number;
  has_analytics: boolean;
  has_custom_branding: boolean;
  has_priority_support: boolean;
  features: string[];
  is_active: boolean;
  display_order: number;
}

export interface PlanResponse extends PlanBase {
  id: number;
  created_at: string;
  updated_at?: string;
}

export interface SubscriptionBase {
  plan_id: number;
  auto_renew: boolean;
  payment_method?: PaymentMethodEnum;
}

export interface SubscriptionResponse {
  id: number;
  user_id: number;
  plan: PlanResponse;
  start_date: string;
  end_date?: string;
  trial_end_date?: string;
  canceled_at?: string;
  status: string;
  auto_renew: boolean;
  payment_method?: PaymentMethodEnum;
  created_at: string;
  updated_at?: string;
}

export interface PaymentBase {
  amount: number;
  currency: CurrencyEnum;
  payment_method: PaymentMethodEnum;
  transaction_type: TransactionTypeEnum;
  description?: string;
  metadata?: Record<string, any>;
}

export interface PaymentCreate extends PaymentBase {
  subscription_id?: number;
  plan_id?: number;
  mobile_number?: string;
  otp?: string;
  card_token?: string;
  card_last4?: string;
  card_brand?: string;
}

export interface PaymentResponse {
  id: number;
  user_id: number;
  subscription_id?: number;
  transaction_id: string;
  external_id?: string;
  amount: number;
  currency: CurrencyEnum;
  payment_method: PaymentMethodEnum;
  transaction_type: TransactionTypeEnum;
  status: PaymentStatusEnum;
  card_last4?: string;
  card_brand?: string;
  description?: string;
  paid_at?: string;
  refunded_at?: string;
  created_at: string;
  updated_at?: string;
}

export interface InvoiceBase {
  amount: number;
  tax_amount: number;
  total_amount: number;
  currency: CurrencyEnum;
  period_start?: string;
  period_end?: string;
  due_date?: string;
  notes?: string;
}

export interface InvoiceCreate extends InvoiceBase {
  subscription_id?: number;
  plan_id?: number;
  items: Array<Record<string, any>>;
}

export interface InvoiceResponse {
  id: number;
  user_id: number;
  subscription_id?: number;
  plan_id?: number;
  invoice_number: string;
  amount: number;
  tax_amount: number;
  total_amount: number;
  currency: CurrencyEnum;
  period_start?: string;
  period_end?: string;
  due_date?: string;
  status: string;
  paid_at?: string;
  pdf_url?: string;
  notes?: string;
  created_at: string;
  updated_at?: string;
}

export interface PaymentIntentRequest {
  amount: number;
  currency: CurrencyEnum;
  payment_method: PaymentMethodEnum;
  plan_id?: number;
  subscription_id?: number;
  mobile_number?: string;
  save_card: boolean;
}

export interface PaymentIntentResponse {
  client_secret?: string;
  payment_intent_id?: string;
  orange_money_url?: string;
  moov_money_url?: string;
  wave_payment_url?: string;
  paypal_approval_url?: string;
  requires_action: boolean;
  status: string;
  message: string;
}

export interface MobileMoneyPayment {
  provider: string;
  phone_number: string;
  amount: number;
  currency: CurrencyEnum;
  otp?: string;
}

export interface CardPayment {
  card_number: string;
  card_exp_month: number;
  card_exp_year: number;
  card_cvc: string;
  card_holder_name: string;
  save_card: boolean;
}

export interface RefundRequest {
  payment_id: number;
  amount?: number;
  reason?: string;
}

export interface WebhookEvent {
  event_type: string;
  data: Record<string, any>;
  signature?: string;
  timestamp: string;
}

export interface UserPaymentPreferences {
  default_payment_method?: PaymentMethodEnum;
  orange_money_number?: string;
  moov_money_number?: string;
  auto_renew_subscription: boolean;
  invoice_email?: string;
}

export interface AddCreditsRequest {
  amount: number;
  payment_method: PaymentMethodEnum;
  currency: CurrencyEnum;
}

export interface PaymentMethod {
  id: string;
  type: PaymentMethodEnum;
  lastFour?: string;
  brand?: string;
  isDefault: boolean;
  createdAt: string;
  expiresAt?: string;
  status: 'active' | 'expired' | 'cancelled';
}

export interface PlanCreate extends PlanBase {}
export interface PlanUpdate {
  name?: string;
  description?: string;
  price?: number;
  is_active?: boolean;
  display_order?: number;
  features?: string[];
}

export interface SubscriptionCreate extends SubscriptionBase {}
export interface SubscriptionUpdate {
  auto_renew?: boolean;
  payment_method?: PaymentMethodEnum;
  status?: string;
}