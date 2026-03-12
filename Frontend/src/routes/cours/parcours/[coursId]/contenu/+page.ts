// src/routes/cours/parcours/[coursId]/contenu/+page.ts
import { coursStore, progressionStore } from "$lib/stores";
import type { Load } from "@sveltejs/kit";

export const load: Load = async ({ params, url }) => {
  const coursId = parseInt(params.coursId ?? '0');
  const page = parseInt(url.searchParams.get('page') || '0');
  const limit = parseInt(url.searchParams.get('limit') || '5');

  try {
    // 1. Charger le cours avec ses questions pour la page demandée
    const coursWithQuestions = await coursStore.fetchCoursWithQuestions(coursId, page, limit);
    const totalQuestions = coursWithQuestions.stats?.nombre_questions_total ?? 0;
    const totalPages = Math.ceil(totalQuestions / limit) || 1;

    // 2. Charger la progression réelle de l'utilisateur pour ce cours
    let progression = await progressionStore.fetchProgressionByCoursId(coursId);

    // Si aucune progression n'existe, on la démarre automatiquement
    if (!progression) {
      const startResponse = await progressionStore.updateCourseProgress(coursId, []);
      progression = startResponse.progression;
    }

    // 3. Retourner toutes les données nécessaires
    return {
      coursId,
      page,
      limit,
      totalPages,                     // calculé une fois pour toute la session
      cours: coursWithQuestions.cours,
      questions: coursWithQuestions.questions,
      stats: coursWithQuestions.stats,
      progression                     // objet complet de type ProgressionCoursResponse
    };
  } catch (error: any) {
    console.error('Erreur lors du chargement du cours:', error);
    throw error;
  }
};