import { writable, derived } from 'svelte/store';
import { api } from '../services/api';
import type {
  PlanResponse,
  SubscriptionResponse,
  PaymentResponse,
  InvoiceResponse,
  PaymentIntentResponse,
  PaymentCreate,
  PaymentIntentRequest,
  MobileMoneyPayment,
  RefundRequest,
  AddCreditsRequest,
  UserPaymentPreferences,
  PaymentMethod,
  PaymentStatusEnum,
  SubscriptionUpdate,
  InvoiceCreate
} from '$lib/types/payment';

interface PaymentState {
  plans: PlanResponse[];
  currentPlan: PlanResponse | null;
  subscription: SubscriptionResponse | null;
  paymentHistory: PaymentResponse[];
  invoices: InvoiceResponse[];
  currentInvoice: InvoiceResponse | null;
  paymentMethods: PaymentMethod[];
  credits: number;
  loading: boolean;
  error: string | null;
  paymentStatus: PaymentStatusEnum | null;
}

const initialState: PaymentState = {
  plans: [],
  currentPlan: null,
  subscription: null,
  paymentHistory: [],
  invoices: [],
  currentInvoice: null,
  paymentMethods: [],
  credits: 0,
  loading: false,
  error: null,
  paymentStatus: null
};

function createPaymentStore() {
  const { subscribe, set, update } = writable<PaymentState>(initialState);

  const paymentStore = {
    subscribe,
    
    // Récupérer tous les plans
    fetchPlans: async (activeOnly: boolean = true) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<PlanResponse[]>(`/payments/plans?active_only=${activeOnly}`);
        
        update(state => ({
          ...state,
          plans: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors du chargement des plans'
        }));
        throw error;
      }
    },

    fetchPlanById: async (plan_id: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<PlanResponse>(`/payments/plans/${plan_id}`);
        
        update(state => ({
          ...state,
          currentPlan: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors du chargement des plans'
        }));
        throw error;
      }
    },

    // Récupérer l'abonnement actuel
    fetchSubscription: async () => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<SubscriptionResponse>('/payments/subscription');
        
        update(state => ({
          ...state,
          subscription: data,
          currentPlan: data.plan,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        // Si l'utilisateur n'a pas d'abonnement, c'est normal
        if (error.response?.status === 404) {
          update(state => ({
            ...state,
            subscription: null,
            currentPlan: null,
            loading: false
          }));
          return null;
        }
        
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors du chargement de l\'abonnement'
        }));
        throw error;
      }
    },

    // Souscrire à un plan
    subscribeToPlan: async (planId: number, paymentMethod: string, autoRenew: boolean = true) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const subscriptionData = {
          plan_id: planId,
          auto_renew: autoRenew,
          payment_method: paymentMethod
        };
        
        const data = await api.post<SubscriptionResponse>('/payments/subscribe', subscriptionData);
        
        update(state => ({
          ...state,
          subscription: data,
          currentPlan: data.plan,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de la souscription au plan'
        }));
        throw error;
      }
    },

    // Mettre à jour l'abonnement
    updateSubscription: async (subscriptionData: SubscriptionUpdate) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.put<SubscriptionResponse>('/payments/subscription', subscriptionData);
        
        update(state => ({
          ...state,
          subscription: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de la mise à jour de l\'abonnement'
        }));
        throw error;
      }
    },

    // Annuler l'abonnement
    cancelSubscription: async () => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        await api.delete<{ message: string }>('/payments/subscription');
        
        update(state => ({
          ...state,
          subscription: null,
          currentPlan: null,
          loading: false
        }));
        
        return { message: 'Abonnement annulé avec succès' };
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de l\'annulation de l\'abonnement'
        }));
        throw error;
      }
    },

    // Créer une intention de paiement
    createPaymentIntent: async (intentData: PaymentIntentRequest) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.post<PaymentIntentResponse>('/payments/create-intent', intentData);
        
        update(state => ({
          ...state,
          loading: false,
          paymentStatus: 'pending' as PaymentStatusEnum
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de la création de l\'intention de paiement'
        }));
        throw error;
      }
    },

    // Traiter un paiement
    processPayment: async (paymentData: PaymentCreate) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.post<PaymentResponse>('/payments/pay', paymentData);
        
        // Mettre à jour l'historique des paiements
        update(state => ({
          ...state,
          paymentHistory: [data, ...state.paymentHistory],
          loading: false,
          paymentStatus: data.status
        }));
        
        // Si c'est un paiement pour un abonnement, recharger l'abonnement
        if (paymentData.subscription_id || paymentData.plan_id) {
          setTimeout(() => {
            paymentStore.fetchSubscription();
          }, 1000);
        }
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          paymentStatus: 'failed' as PaymentStatusEnum,
          error: error.response?.data?.detail || error.message || 'Erreur lors du traitement du paiement'
        }));
        throw error;
      }
    },

    // Traiter un paiement mobile money
    processMobileMoneyPayment: async (mobilePayment: MobileMoneyPayment) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.post<PaymentResponse>('/payments/mobile-money', mobilePayment);
        
        update(state => ({
          ...state,
          paymentHistory: [data, ...state.paymentHistory],
          loading: false,
          paymentStatus: data.status
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          paymentStatus: 'failed' as PaymentStatusEnum,
          error: error.response?.data?.detail || error.message || 'Erreur lors du traitement du paiement mobile money'
        }));
        throw error;
      }
    },

    // Récupérer l'historique des paiements
    fetchPaymentHistory: async (limit: number = 50) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<PaymentResponse[]>(`/payments/history?limit=${limit}`);
        
        update(state => ({
          ...state,
          paymentHistory: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors du chargement de l\'historique des paiements'
        }));
        throw error;
      }
    },

    // Récupérer les factures
    fetchInvoices: async (limit: number = 50) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<InvoiceResponse[]>(`/payments/invoices?limit=${limit}`);
        
        update(state => ({
          ...state,
          invoices: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors du chargement des factures'
        }));
        throw error;
      }
    },

    // Créer une facture
    createInvoice: async (invoiceData: InvoiceCreate) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.post<InvoiceResponse>('/payments/invoices', invoiceData);
        
        update(state => ({
          ...state,
          invoices: [data, ...state.invoices],
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de la création de la facture'
        }));
        throw error;
      }
    },

    // Récupérer une facture spécifique
    fetchInvoiceByNumber: async (invoiceNumber: string) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<InvoiceResponse>(`/payments/invoices/${invoiceNumber}`);
        
        update(state => ({
          ...state,
          currentInvoice: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || `Erreur lors du chargement de la facture ${invoiceNumber}`
        }));
        throw error;
      }
    },

    // Vérifier l'accès à un contenu premium
    checkAccess: async (coursId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const response = await api.get<{ has_access: boolean }>(`/payments/check-access?cours_id=${coursId}`);
        
        update(state => ({
          ...state,
          loading: false
        }));
        
        return response.has_access;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de la vérification de l\'accès'
        }));
        throw error;
      }
    },

    // Ajouter des crédits
    addCredits: async (creditsData: AddCreditsRequest) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const response = await api.post<{ message: string; credits: number }>('/payments/add-credits', creditsData);
        
        update(state => ({
          ...state,
          credits: response.credits,
          loading: false
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de l\'ajout de crédits'
        }));
        throw error;
      }
    },

    // Récupérer le solde de crédits
    fetchCredits: async () => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const response = await api.get<{ credits: number }>('/payments/credits');
        
        update(state => ({
          ...state,
          credits: response.credits,
          loading: false
        }));
        
        return response.credits;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors du chargement des crédits'
        }));
        throw error;
      }
    },

    // Traiter un remboursement (admin)
    processRefund: async (refundData: RefundRequest) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.post<PaymentResponse>('/payments/refund', refundData);
        
        // Mettre à jour l'historique des paiements
        update(state => ({
          ...state,
          paymentHistory: [data, ...state.paymentHistory],
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors du traitement du remboursement'
        }));
        throw error;
      }
    },

    // Mettre à jour les préférences de paiement
    updatePaymentPreferences: async (preferences: Partial<UserPaymentPreferences>) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.put<{ message: string }>('/payments/preferences', preferences);
        
        update(state => ({
          ...state,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.response?.data?.detail || error.message || 'Erreur lors de la mise à jour des préférences'
        }));
        throw error;
      }
    },

    // Réinitialiser le statut de paiement
    resetPaymentStatus: () => {
      update(state => ({ ...state, paymentStatus: null }));
    },

    // Réinitialiser l'état
    reset: () => {
      set(initialState);
    },

    // Réinitialiser les erreurs
    clearError: () => {
      update(state => ({ ...state, error: null }));
    }
  };

  return paymentStore;
}

export const paymentStore = createPaymentStore();

// Store dérivé pour les plans populaires
export const popularPlans = derived(paymentStore, ($paymentStore) => {
  return $paymentStore.plans
    .filter(plan => plan.plan_type === 'premium')
    .sort((a, b) => a.price - b.price)
    .slice(0, 3);
});

// Store dérivé pour le résumé de l'abonnement
export const subscriptionSummary = derived(paymentStore, ($paymentStore) => {
  if (!$paymentStore.subscription) return null;
  
  const { subscription, currentPlan } = $paymentStore;
  const now = new Date();
  const endDate = subscription.end_date ? new Date(subscription.end_date) : null;
  
  let status = 'active';
  let daysRemaining = 0;
  
  if (endDate) {
    daysRemaining = Math.max(0, Math.ceil((endDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24)));
    if (daysRemaining === 0) status = 'expiring_today';
    if (daysRemaining < 0) status = 'expired';
  }
  
  return {
    status,
    planName: currentPlan?.name || 'Inconnu',
    price: currentPlan?.price || 0,
    currency: currentPlan?.currency || 'XOF',
    startDate: subscription.start_date,
    endDate: subscription.end_date,
    daysRemaining,
    autoRenew: subscription.auto_renew,
    paymentMethod: subscription.payment_method,
    features: currentPlan?.features || []
  };
});


// Store dérivé pour le résumé financier
export const financialSummary = derived(paymentStore, ($paymentStore) => {
  const totalSpent = $paymentStore.paymentHistory
    .filter(p => p.status === 'completed' && p.transaction_type !== 'refund')
    .reduce((sum, p) => sum + p.amount, 0);
  
  const totalRefunded = $paymentStore.paymentHistory
    .filter(p => p.status === 'refunded' || p.transaction_type === 'refund')
    .reduce((sum, p) => sum + p.amount, 0);
  
  const lastPayment = $paymentStore.paymentHistory[0];
  
  return {
    totalSpent,
    totalRefunded,
    netSpent: totalSpent - totalRefunded,
    credits: $paymentStore.credits,
    lastPayment: lastPayment ? {
      date: lastPayment.paid_at || lastPayment.created_at,
      amount: lastPayment.amount,
      method: lastPayment.payment_method
    } : null,
    invoicesCount: $paymentStore.invoices.length,
    activeSubscription: $paymentStore.subscription ? true : false
  };
});

// Store dérivé pour les paiements récents
export const recentPayments = derived(paymentStore, ($paymentStore) => {
  return $paymentStore.paymentHistory
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
    .slice(0, 10)
    .map(payment => ({
      id: payment.id,
      date: payment.paid_at || payment.created_at,
      amount: payment.amount,
      currency: payment.currency,
      method: payment.payment_method,
      status: payment.status,
      description: payment.description
    }));
});

// Store dérivé pour les plans gratuits
export const freePlan = derived(paymentStore, ($paymentStore) => {
  return $paymentStore.plans.filter(plan => plan.plan_type === 'free');
});
