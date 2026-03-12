// cours/+page.ts
import { api } from '$lib/services/api';
import { coursStore } from '$lib/stores';
import type { MatiereResponse } from '$lib/types';
import type { Load } from '@sveltejs/kit';

export const load: Load = async () => {
  try {
    // 🔹 Cours publics
    const coursResponse = await coursStore.fetchAllCourses();

    const cours = coursResponse.data ?? [];
    // 🔹 Matières (premium)
    let matieres: MatiereResponse[] = [];

    try {
      matieres = await api.get<MatiereResponse[]>('/cours/matiere');
    } catch (error: any) {
      // 401 / 403 → utilisateur non premium
      if (error.response?.status !== 401 && error.response?.status !== 403) {
        throw error;
      }
    }

    return {
      cours,
      matieres,
      pagination: {
        page: coursResponse.page,
        limit: coursResponse.limit,
        total: coursResponse.total,
        total_pages: coursResponse.total_pages,
        hasMore: coursResponse.page < coursResponse.total_pages
      }
    };
  } catch (error) {
    console.error('Erreur lors du chargement des données:', error);

    return {
      cours: [],
      matieres: [],
      pagination: {
        page: 1,
        limit: 12,
        total: 0,
        total_pages: 0,
        hasMore: false
      }
    };
  }
};
