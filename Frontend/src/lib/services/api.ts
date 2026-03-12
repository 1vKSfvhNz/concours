import axios, { type AxiosInstance, type AxiosRequestConfig, type AxiosResponse } from 'axios';
import { browser } from '$app/environment';
import { authStore } from '$lib/stores/auth';
import { goto } from '$app/navigation';
import Swal from 'sweetalert2';

const API_URL = import.meta.env.VITE_API_URL;

class ApiStore {
	public axiosInstance: AxiosInstance;

	// Flag pour éviter les boucles infinies
	private isRefreshing = false;
	private failedQueue: Array<{
		resolve: (value: any) => void;
		reject: (error: any) => void;
		config: AxiosRequestConfig;
	}> = [];

	// Flag pour éviter les alertes multiples
	private isShowingAlert = false;

	private processQueue = (error: any, token: string | null = null) => {
		this.failedQueue.forEach((prom) => {
			if (error) {
				prom.reject(error);
			} else {
				if (token && prom.config.headers) {
					prom.config.headers.Authorization = `Bearer ${token}`;
				}
				this.axiosInstance(prom.config).then(prom.resolve).catch(prom.reject);
			}
		});
		this.failedQueue = [];
	};

	// Affiche une alerte SweetAlert2 et redirige vers la page de login
	private async showSessionExpiredAlert(
		title = 'Session expirée',
		text = 'Votre session a expiré. Veuillez vous reconnecter.'
	) {
		if (!browser || this.isShowingAlert || window.location.pathname === '/auth/login') return;
		this.isShowingAlert = true;
		await Swal.fire({
			icon: 'error',
			title,
			text,
			confirmButtonText: 'OK',
			allowOutsideClick: false,
			allowEscapeKey: false
		});
		this.isShowingAlert = false;
		goto('/auth/login');
	}

	constructor() {
		this.axiosInstance = axios.create({
			baseURL: API_URL,
			headers: {
				'Content-Type': 'application/json'
			}
		});

		this.setupInterceptors();
		this.setupLoggingInterceptors();
	}

	private setupInterceptors() {
		// Request interceptor
		this.axiosInstance.interceptors.request.use(
			(config) => {
				if (browser) {
					const token = localStorage.getItem('access_token');
					if (token) {
						config.headers.Authorization = `Bearer ${token}`;
					}
				}
				return config;
			},
			(error) => Promise.reject(error)
		);

		// Response interceptor principal (gestion des erreurs et refresh token)
		this.axiosInstance.interceptors.response.use(
			(response) => response,
			async (error) => {
				const originalRequest = error.config;
				const status = error.response?.status;
				const errorDetail = error.response?.data?.detail || error.response?.data?.message || 'Erreur inconnue';
				const isAuthEndpoint = originalRequest.url?.includes('/auth/');

				// Gestion des erreurs 401 et 403
				if (status === 401 || status === 403) {
					// Ne pas interférer avec les endpoints d'authentification
					if (isAuthEndpoint) {
						console.error('Erreur d’authentification :', error.response?.data);
						return Promise.reject(error);
					}

					// Pour les 403, pas de tentative de refresh, on affiche l'alerte
					if (status === 403) {
						await this.showSessionExpiredAlert(
							'Accès refusé',
							errorDetail
						);
						return Promise.reject(error);
					}

					// Pour les 401, tentative de refresh token
					if (status === 401 && !originalRequest._retry && !originalRequest.url?.includes('/auth/refresh-token')) {
						if (this.isRefreshing) {
							// Mise en file d'attente
							return new Promise((resolve, reject) => {
								this.failedQueue.push({ config: originalRequest, resolve, reject });
							});
						}

						originalRequest._retry = true;
						this.isRefreshing = true;

						try {
							const refreshToken = localStorage.getItem('refresh_token');
							if (!refreshToken) throw new Error('Aucun refresh token disponible');

							// Appel au endpoint de refresh sans passer par l'intercepteur
							const refreshAxios = axios.create({
								baseURL: API_URL,
								headers: { 'Content-Type': 'application/json' }
							});
							const { data } = await refreshAxios.post('/auth/refresh-token', {
								refresh_token: refreshToken
							});

							const newAccessToken = data.access_token || data.token;
							if (!newAccessToken) throw new Error('Pas de token dans la réponse');

							localStorage.setItem('access_token', newAccessToken);
							if (data.refresh_token) localStorage.setItem('refresh_token', data.refresh_token);

							this.axiosInstance.defaults.headers.common['Authorization'] = `Bearer ${newAccessToken}`;
							this.processQueue(null, newAccessToken);

							originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
							return this.axiosInstance(originalRequest);
						} catch (refreshError) {
							this.processQueue(refreshError, null);
							if (browser) {
								authStore.logout();
								localStorage.removeItem('access_token');
								localStorage.removeItem('refresh_token');
								await this.showSessionExpiredAlert();
							}
							return Promise.reject(refreshError);
						} finally {
							this.isRefreshing = false;
						}
					}
				}

				return Promise.reject(error);
			}
		);
	}

	private setupLoggingInterceptors() {
		// Intercepteur de requête pour le logging
		this.axiosInstance.interceptors.request.use(
			(config) => {
				console.log('Requête envoyée :', {
					url: config.url,
					method: config.method,
					data: config.data,
					headers: config.headers
				});
				return config;
			},
			(error) => {
				console.error('Erreur de requête :', error);
				return Promise.reject(error);
			}
		);

		// Intercepteur de réponse pour le logging (sans redirection)
		this.axiosInstance.interceptors.response.use(
			(response) => {
				console.log('Réponse reçue :', {
					status: response.status,
					data: response.data
				});
				return response;
			},
			async (error) => {
				console.error('Erreur de réponse :', {
					message: error.message,
					status: error.response?.status,
					data: error.response?.data,
					url: error.config?.url
				});
				return Promise.reject(error);
			}
		);
	}

	// Méthodes HTTP
	get = async <T>(url: string, config?: AxiosRequestConfig): Promise<T> => {
		const response = await this.axiosInstance.get<T>(url, config);
		return response.data;
	};

	post = async <T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> => {
		const response = await this.axiosInstance.post<T>(url, data, config);
		return response.data;
	};

	put = async <T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> => {
		const response = await this.axiosInstance.put<T>(url, data, config);
		return response.data;
	};

	delete = async <T>(url: string, config?: AxiosRequestConfig): Promise<T> => {
		const response = await this.axiosInstance.delete<T>(url, config);
		return response.data;
	};

	patch = async <T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> => {
		const response = await this.axiosInstance.patch<T>(url, data, config);
		return response.data;
	};

	request = async <T>(config: AxiosRequestConfig): Promise<AxiosResponse<T>> => {
		return await this.axiosInstance.request<T>(config);
	};
}

export const api = new ApiStore();