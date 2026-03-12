// src/routes/tests/[testId]/+page.ts
import { error, type Load } from '@sveltejs/kit';

export const load: Load = async ({ params }) => {
  const { testId } = params;
  
  // Essayer de récupérer l'examen depuis le localStorage
  const examenLocal = localStorage.getItem(`examen_demo_${testId}`);
  
  if (examenLocal) {
    const {examen, reponse, ordre_reponses, timestamp, expire} = JSON.parse(examenLocal);

    return {
      examen: examen,
      reponsesSauvegardees: reponse,
      ordreReponses: ordre_reponses,
      meta: {
        title: `Test en cours - ${examen.type_concours}`,
        description: `Passez votre test QCM sur ${examen.type_concours}`
      }
    };
  }
  
  // Si pas trouvé, renvoyer une erreur 404
  throw error(404, 'Test non trouvé ou expiré. Les tests démo expirent après 24h.');
};
