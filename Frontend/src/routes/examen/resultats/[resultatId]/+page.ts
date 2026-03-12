// src/routes/tests/results/[resultId]/+page.ts
import { browser } from '$app/environment';
import { examenStore } from '$lib/stores/examen';
import type { Load } from '@sveltejs/kit';

export const load: Load = async ({ params }) => {
    const uuid = params.resultatId; // ou le nom du dossier dynamique
    // Si on est côté serveur, retourner des valeurs par défaut
    if (!browser || !uuid) {
        return {
            resultat: null,
            meta: {
                title: 'Résultats',
                description: 'Résultats de l\'examen'
            }
        };
    }

    // Essayer de récupérer le dernier résultat
    const resultat = await examenStore.recupererResultat(uuid);
    
    if (!resultat) {
        return {
            resultat: null,
            meta: {
                title: 'Aucun résultat',
                description: 'Vous n\'avez pas encore passé d\'examen.'
            }
        };
    }
    
    return {
        resultat: resultat,
        meta: {
            title: `Résultats de ${resultat.mode} - ${resultat.score}/${resultat.total_questions}`,
            description: `Votre score : ${resultat.pourcentage}% - ${resultat.score} bonnes réponses sur ${resultat.total_questions}`
        }
    };    
};