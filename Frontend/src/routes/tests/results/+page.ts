// src/routes/tests/results/+page.ts
import { redirect, type Load } from '@sveltejs/kit';
import { ExamenPublicAPI } from '$lib/stores/examen_public';

export const load: Load = async ({ url, depends }) => {
  const testId = url.searchParams.get('testId');
  
  // Dépendance pour le rechargement
  depends('app:examen');
  
  // Si aucun testId n'est fourni, chercher dans le localStorage
  if (!testId) {
    // Essayer de récupérer le dernier résultat
    const resultats = ExamenPublicAPI.recupererResultats();
    if (resultats.length > 0) {
      const dernierResultat = resultats[resultats.length - 1];
      // Rediriger avec l'ID du dernier résultat
      throw redirect(302, `/tests/results?testId=${dernierResultat.id}`);
    } else {
      // Aucun résultat trouvé, rediriger vers la page des tests
      throw redirect(302, '/tests');
    }
  }
  
  // Récupérer les résultats depuis localStorage
  const resultats = ExamenPublicAPI.recupererResultats();
  const resultat = resultats.find(r => r.id === testId);
  
  if (!resultat) {
    // Si le résultat spécifique n'est pas trouvé, 
    // rediriger vers la page des tests avec un message
    throw redirect(302, '/tests?error=resultat_non_trouve');
  }
  
  return {
    resultat,
    meta: {
      title: `Résultats du test - ${resultat.score}/${resultat.total_questions}`,
      description: `Votre score : ${resultat.pourcentage}% - ${resultat.score} bonnes réponses sur ${resultat.total_questions}`
    }
  };
};