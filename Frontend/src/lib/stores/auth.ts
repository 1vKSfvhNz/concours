import { writable, get } from 'svelte/store';
import { browser } from '$app/environment';
import axios from 'axios';   // ✅ import statique
import { api } from '$lib/services/api'; // Import de l'instance api configurée
import type { AuthState, User, LoginForm, VerifyRegistrationForm, 
              ResendCodeRequest, ResendCodeResponse, 
              PasswordResetRequestResponse,
              PasswordResetResponse} from '$lib/types';

// Types pour les réponses API
interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: string;
  username: string;
  email: string;
  is_superuser?: boolean;
  user_id?: number;
}

interface RegistrationCodeResponse {
  success: boolean;
  message: string;
  email: string;
  attempts_remaining: number;
}

interface LoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: string | number;
  username: string;
  email: string;
  is_superuser?: boolean;
  user_id?: number;
}

// État initial
const initialState: AuthState = {
  user: null,
  isAuthenticated: false,
  loading: true,
  token: null
};

// Store pour les données d'inscription temporaires
const registrationStore = writable<{
  email: string;
  username?: string;
  full_name?: string;
  loginCode: string; // Code de connexion choisi par l'utilisateur
  emailCode: string; // Code envoyé par email
  loginCodeSet: boolean; // Indique si l'utilisateur a choisi son code de connexion
  emailCodeSent: boolean; // Indique si le code email a été envoyé
}>({
  email: '',
  username: undefined,
  full_name: undefined,
  loginCode: '',
  emailCode: '',
  loginCodeSet: false,
  emailCodeSent: false
});

// Créer le store d'authentification
function createAuthStore() {
  const store = writable<AuthState>(initialState);
  const { subscribe, set } = store;

  const logout = () => {
    if (browser) {
      localStorage.removeItem('user');
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('token_type');
    }
    
    set({
      user: null,
      isAuthenticated: false,
      loading: false,
      token: null
    });
  }

  // Initialiser depuis localStorage si en browser
  if (browser) {
    const storedUser = localStorage.getItem('user');
    const storedToken = localStorage.getItem('access_token');
    const storedRefreshToken = localStorage.getItem('refresh_token');
    
    // Vérifier si le refresh token existe pour valider l'authentification
    if (storedUser && storedToken && storedRefreshToken) {
      set({
        user: JSON.parse(storedUser),
        isAuthenticated: true,
        loading: false,
        token: storedToken
      });
    } else {
      // Si pas de refresh token, déconnecter
      if (storedUser || storedToken) {
        logout();
      }
      set({ ...initialState, loading: false });
    }
  }

  return {
    subscribe,
    logout,
    
    // Étape 1: L'utilisateur saisit son email et choisit un code de connexion
    initRegistration: (data: {
      email: string;
      username: string;
      full_name?: string;
      loginCode: string; // Code de connexion choisi par l'utilisateur
    }): { success: boolean; error?: string } => {
      // Validation: le code de connexion doit être 6 chiffres
      if (!/^\d{6}$/.test(data.loginCode)) {
        return { 
          success: false, 
          error: 'Le code de connexion doit contenir exactement 6 chiffres.' 
        };
      }
      
      // Stocker les données temporairement
      registrationStore.set({
        email: data.email,
        username: data.username,
        full_name: data.full_name,
        loginCode: data.loginCode,
        emailCode: '',
        loginCodeSet: true,
        emailCodeSent: false
      });
      
      return { success: true };
    },
    
    // Étape 2: Demander l'envoi du code de confirmation par email
    requestEmailCode: async (): Promise<{ 
      success: boolean;
      error?: string;
      data?: RegistrationCodeResponse;
    }> => {
      try {
        const registrationData = get(registrationStore);
        
        if (!registrationData.loginCodeSet) {
          return { 
            success: false, 
            error: 'Veuillez d\'abord choisir un code de connexion.' 
          };
        }
        
        // Utilisation de l'instance api configurée avec le bon type
        const response = await api.post<RegistrationCodeResponse>('/auth/request-registration-code', {
          email: registrationData.email,
          login_code: registrationData.loginCode, // Envoyer le code de connexion choisi
          username: registrationData.username,
          full_name: registrationData.full_name
        });
        
        // Mettre à jour le store pour indiquer que le code email a été envoyé
        registrationStore.update(data => ({
          ...data,
          emailCodeSent: true
        }));
        
        return { 
          success: true, 
          data: response
        };
      } catch (error: any) {
        console.error('Request email code error:', error);
        return { 
          success: false, 
          error: error.response?.data?.detail || 'Erreur lors de l\'envoi du code par email. Veuillez réessayer.' 
        };
      }
    },

    resendEmailCode: async (email?: string): Promise<{ 
      success: boolean;
      error?: string;
      data?: ResendCodeResponse;
    }> => {
      try {
        const registrationData = get(registrationStore);
        
        // Utiliser l'email passé en paramètre ou celui du store d'inscription
        const targetEmail = email || registrationData.email;
        
        if (!targetEmail) {
          return { 
            success: false, 
            error: 'Aucun email fourni. Veuillez saisir votre email.' 
          };
        }
        
        // Créer la requête avec le type ResendCodeRequest
        const requestData: ResendCodeRequest = {
          email: targetEmail
        };
        
        // Utilisation de l'instance api configurée
        const response = await api.post<ResendCodeResponse>('/auth/resend-email-code', requestData);
        
        // Si c'est dans le contexte d'inscription, mettre à jour le store
        if (!email && registrationData.email === targetEmail) {
          registrationStore.update(data => ({
            ...data,
            emailCodeSent: true
          }));
        }
        
        return { 
          success: true, 
          data: response
        };
      } catch (error: any) {
        console.error('Resend email code error:', error);
        
        let errorMessage = 'Erreur lors du renvoi du code par email.';
        
        if (error.response?.status === 400) {
          errorMessage = error.response?.data?.detail || 'Email invalide ou trop de tentatives.';
        } else if (error.response?.status === 404) {
          errorMessage = 'Aucune inscription en cours pour cet email.';
        } else if (error.response?.status === 429) {
          errorMessage = 'Trop de tentatives. Veuillez patienter avant de réessayer.';
        }
        
        return { 
          success: false, 
          error: errorMessage
        };
      }
    },
    
    // Étape 3: Finaliser l'inscription avec le code reçu par email
    completeRegistration: async (emailCode: string): Promise<{ 
      success: boolean; 
      error?: string;
      data?: TokenResponse;
    }> => {
      try {
        // Validation: le code email doit être 6 chiffres
        if (!/^\d{6}$/.test(emailCode)) {
          return { 
            success: false, 
            error: 'Le code de confirmation doit contenir exactement 6 chiffres.' 
          };
        }
        
        const registrationData = get(registrationStore);
        
        if (!registrationData.loginCodeSet) {
          return { 
            success: false, 
            error: 'Session d\'inscription invalide. Veuillez recommencer.' 
          };
        }
        
        const registerData: VerifyRegistrationForm = {
          email: registrationData.email,
          code: emailCode
        };
        
        // D'abord, envoyer le code email pour valider l'inscription
        const tokenResponse = await api.post<TokenResponse>('/auth/register', registerData);
                        
        if (tokenResponse.access_token && tokenResponse.token_type) {
          // Stocker les tokens
          localStorage.setItem('access_token', tokenResponse.access_token);
          localStorage.setItem('refresh_token', tokenResponse.refresh_token);
          localStorage.setItem('token_type', tokenResponse.token_type);
          
          // Récupérer les informations utilisateur
          const userResponse = await api.get('/users/me');
          const user = userResponse as User;
          
          if (browser) {
            localStorage.setItem('user', JSON.stringify(user));
          }
          
          set({
            user,
            isAuthenticated: true,
            loading: false,
            token: tokenResponse.access_token
          });
          
          // Réinitialiser le store d'inscription
          registrationStore.set({
            email: '',
            username: '',
            full_name: undefined,
            loginCode: '',
            emailCode: '',
            loginCodeSet: false,
            emailCodeSent: false
          });
          
          return { 
            success: true, 
            data: tokenResponse
          };
        }
        
        return { 
          success: false, 
          error: 'Erreur lors de la connexion après l\'inscription.' 
        };
      } catch (error: any) {
        console.error('Complete registration error:', error);
        return { 
          success: false, 
          error: error.response?.data?.detail || 'Erreur lors de la finalisation de l\'inscription.' 
        };
      }
    },
    
    login: async (email: string, code: string): Promise<{ success: boolean; error?: string; data?: LoginResponse }> => {
      try {
        if (!/^\d{6}$/.test(code)) {
          return { success: false, error: 'Le code doit contenir exactement 6 chiffres.' };
        }

        const loginData: LoginForm = {
          email: email.trim().toLowerCase(),
          code: code.trim(),
          device_name: navigator.userAgent
        };

        // 1. Login
        const tokenResponse = await api.post<LoginResponse>('/auth/login', loginData);
        if (!tokenResponse?.access_token || !tokenResponse?.refresh_token || !tokenResponse?.token_type) {
          return { success: false, error: 'Réponse d’authentification invalide.' };
        }

        // 2. Stocker les tokens
        localStorage.setItem('access_token', tokenResponse.access_token);
        localStorage.setItem('refresh_token', tokenResponse.refresh_token);
        localStorage.setItem('token_type', tokenResponse.token_type);

        // 3. Récupérer utilisateur
        let user: User;
        try {
          user = await api.get<User>('/users/me');
        } catch (userError) {
          // Nettoyer les tokens car l'utilisateur n'est pas récupérable
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          localStorage.removeItem('token_type');
          return {
            success: false,
            error: 'Impossible de récupérer les informations utilisateur.'
          };
        }

        if (browser) {
          localStorage.setItem('user', JSON.stringify(user));
        }

        // 4. Mettre à jour le store
        set({
          user,
          isAuthenticated: true,
          loading: false,
          token: tokenResponse.access_token
        });

        return { success: true, data: tokenResponse };
      } catch (error: any) {
        console.error('Login error:', error);
        const errorMessage = error?.response?.data?.detail || 'Erreur lors de la connexion.';
        return { success: false, error: errorMessage };
      }
    },

    requestPasswordReset: async (email: string): Promise<{ 
      success: boolean;
      error?: string;
      message?: string;
      attempts_remaining?: number;
    }> => {
      try {
        if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
          return { 
            success: false, 
            error: 'Veuillez fournir une adresse email valide.' 
          };
        }

        const response = await api.post<PasswordResetRequestResponse>(
          '/auth/request-password-reset', 
          { email: email.trim().toLowerCase() }
        );

        return {
          success: true,
          message: response.message || 'Code de réinitialisation envoyé par email',
          attempts_remaining: response.attempts_remaining
        };
      } catch (error: any) {
        console.error('Request password reset error:', error);
        const errorMessage = error.response?.data?.detail 
          || 'Erreur lors de la demande de réinitialisation.';
        
        return { 
          success: false, 
          error: errorMessage 
        };
      }
    },

    resendPasswordResetCode: async (email: string): Promise<{ 
      success: boolean;
      error?: string;
      message?: string;
      attempts_remaining?: number;
    }> => {
      try {
        if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
          return { 
            success: false, 
            error: 'Veuillez fournir une adresse email valide.' 
          };
        }

        const response = await api.post<PasswordResetRequestResponse>(
          '/auth/resend-password-reset-code',
          { email: email.trim().toLowerCase() }
        );

        return {
          success: true,
          message: response.message || 'Nouveau code de réinitialisation envoyé',
          attempts_remaining: response.attempts_remaining
        };
      } catch (error: any) {
        console.error('Resend password reset code error:', error);
        const errorMessage = error.response?.data?.detail 
          || 'Erreur lors du renvoi du code.';
        
        return { 
          success: false, 
          error: errorMessage 
        };
      }
    },

    resetPassword: async (
      email: string,
      resetCode: string,
      newLoginCode: string
    ): Promise<{ 
      success: boolean;
      error?: string;
      message?: string;
    }> => {
      try {
        if (!/^\d{6}$/.test(resetCode)) {
          return { 
            success: false, 
            error: 'Le code de réinitialisation doit contenir exactement 6 chiffres.' 
          };
        }

        if (!/^\d{6}$/.test(newLoginCode)) {
          return { 
            success: false, 
            error: 'Le nouveau code doit contenir exactement 6 chiffres.' 
          };
        }

        const response = await api.post<PasswordResetResponse>(
          '/auth/reset-password',
          {
            email: email.trim().toLowerCase(),
            reset_code: resetCode.trim(),
            new_login_code: newLoginCode.trim()
          }
        );

        return {
          success: true,
          message: response.message || 'Code de connexion mis à jour avec succès.'
        };
      } catch (error: any) {
        console.error('Reset password error:', error);
        const errorMessage = error.response?.data?.detail 
          || 'Erreur lors de la réinitialisation du code.';
        
        return { 
          success: false, 
          error: errorMessage 
        };
      }
    },

    // Vérifier si l'utilisateur est authentifié
    isAuthenticated: () => {
      return get({ subscribe }).isAuthenticated;
    },
    
    // Rafraîchir le token (pour une utilisation manuelle si nécessaire)
    refreshToken: async (): Promise<{ 
      success: boolean; 
      error?: string; 
      data?: TokenResponse 
    }> => {
      try {
        // Vérifier si un refresh token existe
        const refreshToken = localStorage.getItem('refresh_token');
        if (!refreshToken) {
          return { 
            success: false, 
            error: 'Aucun refresh token disponible' 
          };
        }

        const response = await axios.post<TokenResponse>(
          `${import.meta.env.VITE_API_URL}/auth/refresh-token`,
          { refresh_token: refreshToken },
          {
            headers: {
              'Content-Type': 'application/json'
            }
          }
        );

        const tokenResponse = response.data;

        if (tokenResponse.access_token && tokenResponse.token_type) {
          // Mettre à jour les tokens dans le localStorage
          localStorage.setItem('access_token', tokenResponse.access_token);
          localStorage.setItem('token_type', tokenResponse.token_type);
          
          // Stocker le nouveau refresh token s'il est fourni (rotation de token)
          if (tokenResponse.refresh_token) {
            localStorage.setItem('refresh_token', tokenResponse.refresh_token);
          }

          // Mettre à jour le store
          const currentState = get({ subscribe });
          set({
            ...currentState,
            token: tokenResponse.access_token
          });

          return { 
            success: true, 
            data: tokenResponse 
          };
        }

        return { 
          success: false, 
          error: 'Réponse invalide lors du rafraîchissement du token.' 
        };
      } catch (error: any) {
        console.error('Refresh token error:', error);
        
        // En cas d'erreur 401 (refresh token invalide ou expiré), déconnecter
        if (error.response?.status === 401) {
          logout();
          return { 
            success: false, 
            error: 'Session expirée. Veuillez vous reconnecter.' 
          };
        }
        
        return { 
          success: false, 
          error: error.response?.data?.detail || 'Erreur lors du rafraîchissement du token.' 
        };
      }
    },
    
    // Récupérer l'état actuel
    getState: () => {
      return get({ subscribe });
    },
    
    // Récupérer le store d'inscription
    getRegistrationStore: () => {
      return registrationStore;
    },
    
    // Réinitialiser le store d'inscription
    resetRegistration: () => {
      registrationStore.set({
        email: '',
        username: undefined,
        full_name: undefined,
        loginCode: '',
        emailCode: '',
        loginCodeSet: false,
        emailCodeSent: false
      });
    },
    
    getUserResponse: (): User | null => {
      const storedUser = localStorage.getItem('user');
      if (!storedUser) return null;
      try {
        return JSON.parse(storedUser) as User;
      } catch (e) {
        console.error('Erreur lors de la lecture de l’utilisateur depuis localStorage', e);
        return null;
      }
    },

    getUserId: (): number | null => {
      const storedUser = localStorage.getItem('user');
      if (!storedUser) return null;
      try {
        return (JSON.parse(storedUser) as User).id;
      } catch {
        return null;
      }
    },
    
    // Récupérer le token d'accès
    getAccessToken: () => {
      return localStorage.getItem('access_token');
    },
    
    // Récupérer le refresh token
    getRefreshToken: () => {
      return localStorage.getItem('refresh_token');
    },
    
    // Vérifier si un refresh token existe
    hasRefreshToken: () => {
      return !!localStorage.getItem('refresh_token');
    }
  };
}

export const authStore = createAuthStore();