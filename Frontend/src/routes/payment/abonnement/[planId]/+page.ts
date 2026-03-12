import { paymentStore } from "$lib/stores";
import type { PlanResponse } from "$lib/types";
import { error } from '@sveltejs/kit';

// payment/abonnement/[planId]/+page.ts
export const ssr = false;
export const csr = true;

export async function load({ params }: { params: any }) {
  const planId = parseInt(params.planId);
  
  // Validation du planId
  if (isNaN(planId)) {
    throw error(400, 'ID de plan invalide');
  }

  try {
    const currentPlan: PlanResponse = await paymentStore.fetchPlanById(planId);
    
    if (!currentPlan) {
      throw error(404, 'Plan non trouvé');
    }
    
    return {
      title: 'Souscription au plan',
      description: 'Finalisez votre abonnement en choisissant votre méthode de paiement',
      currentPlan: currentPlan
    };
  } catch (err: any) {
    // Gérer les erreurs spécifiques
    if (err.status === 404) {
      throw error(404, 'Plan non trouvé');
    }
    
    throw error(500, 'Erreur lors du chargement du plan');
  }
}