// src/routes/cours/[id]/+page.ts
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ params }) => {
  const coursId = parseInt(params.id);
  
  return {
    coursId
  };
};