// src/routes/tests/+page.ts
import type { Load } from '@sveltejs/kit';
import { ExamenPublicAPI, type ConcoursDemoResponse } from '$lib/stores/examen_public';

export const load: Load = async ({ fetch }) => {
  try {
    // Récupérer les concours disponibles
    const concoursDemo: ConcoursDemoResponse = await ExamenPublicAPI.getConcoursDisponibles();
    
    // Récupérer les statistiques
    const stats = await ExamenPublicAPI.getDemoStats();

    // Retourner les données sans utiliser alert() (qui n'existe pas côté serveur)
    return {
      concoursDemo,
      stats,
      meta: {
        title: 'Tests QCM Gratuits - Entraînement Sans Inscription',
        description: 'Pratiquez avec nos tests QCM gratuits. Pas besoin de compte !'
      }
    };
  } catch (err) {
    console.error('Erreur lors du chargement de la page tests:', err);
    return {
      concoursDemo: { total: 0, concours: [], message: '', limitations: { max_questions: 0, expiration: '', access: '' } },
      stats: null,
      error: err instanceof Error ? err.message : 'Erreur inconnue'
    };
  }
};