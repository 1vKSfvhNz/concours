// src/routes/examen/passer/+page.ts
import type { PageLoad } from "./$types";
import type { ExamenResponse } from "$lib/types";
import { examenStore } from "$lib/stores/examen";

export const ssr = false;

export const load: PageLoad = async () => {
  let examen: ExamenResponse;
  let reponsesSauvegardees: Record<number, number | number[]> = {};
  let duree = 0;

  const examenEnCours = examenStore.recupererExamenEnCours();

  if (examenEnCours) {
    examen = examenEnCours.examen;
    reponsesSauvegardees = examenEnCours.reponses;
    duree = examenEnCours.duree;
  } else {
    examen = await examenStore.genererExamenDepuisStockage();
    duree = 0; // nouveau examen
  }

  return {
    examen,
    reponsesSauvegardees,
    duree
  };
};
