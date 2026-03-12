// Désactive le SSR et force le CSR pour cette page
export const ssr = false;
export const csr = true;

import { browser } from '$app/environment';
import { paymentStore } from '$lib/stores';
import type { PlanResponse, SubscriptionResponse } from '$lib/types/payment';
import type { Load } from '@sveltejs/kit';

export const load: Load = async ({ parent }) => {
  await parent();

  let plans: PlanResponse[] = [];
  let subscription: SubscriptionResponse | null = null;

  if (browser) {
    try {
      // Charger les plans
      plans = await paymentStore.fetchPlans(true);
      
      // Charger l'abonnement
      try {
        subscription = await paymentStore.fetchSubscription();
      } catch (error: any) {
        // Si 404, c'est normal (pas d'abonnement)
        if (error.response?.status !== 404) {
          console.error('Erreur lors du chargement de l\'abonnement:', error);
        }
      }
    } catch (error) {
      console.error('Erreur lors du chargement des données via api:', error);
    }
  }

  return {
    plans,          // Tous les plans sans filtrage
    subscription,
    seo: {
      title: 'Plans d\'abonnement - Plateforme d\'apprentissage',
      description: 'Choisissez le plan d\'abonnement qui correspond le mieux à vos besoins d\'apprentissage. Plans gratuits et premium disponibles.',
      keywords: ['abonnement', 'plans', 'tarifs', 'apprentissage', 'cours en ligne']
    }
  };
};