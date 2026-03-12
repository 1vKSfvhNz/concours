// src/routes/examen/+page.ts
import type { PageLoad } from "./$types";
import { goto } from "$app/navigation";
import { examenStore } from "$lib/stores/examen";

export const ssr = false;
export const csr = true;

export const load: PageLoad = async () => {
  const examenEnCours = examenStore.recupererExamenEnCours();

  if (examenEnCours) {
    // Redirection vers l'examen en cours
    goto("/examen/passer");
  }

  return {};
};
