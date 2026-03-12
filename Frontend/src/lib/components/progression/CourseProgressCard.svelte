<script lang="ts">
  import type { CoursAvecProgression } from '$lib/types/cours';
  import { coursStore } from '$lib/stores/cours';

  export let cours: CoursAvecProgression;
  
  function startCourse() {
    coursStore.startCours(cours.cours_id);
  }
  
  function formatDate(dateString?: string) {
    if (!dateString) return '';
    return new Date(dateString).toLocaleDateString();
  }
</script>

<div class="course-progress-card">
  <div class="course-header">
    <h4>{cours.titre}</h4>
    <div class="course-meta">
      <span class="type-badge">{cours.type_concours}</span>
      {#if cours.est_premium}
        <span class="premium-badge">Premium</span>
      {/if}
    </div>
  </div>
  
  <div class="course-description">
    <p>{cours.description || 'Aucune description disponible'}</p>
  </div>
  
  {#if cours.progression}
    <div class="progress-section">
      <div class="progress-bar">
        <div 
          class="progress-fill" 
          style="width: {cours.progression.pourcentage_completion}%"
        ></div>
      </div>
      <div class="progress-info">
        <span>{cours.progression.pourcentage_completion}% terminé</span>
        <span class="status-badge {cours.progression.statut}">
          {cours.progression.statut === 'termine' ? 'Terminé' : 
           cours.progression.statut === 'en_cours' ? 'En cours' : 'Non commencé'}
        </span>
      </div>
    </div>
    
    <div class="course-details">
      <div class="detail-item">
        <span class="label">Débuté le</span>
        <span class="value">{formatDate(cours.progression.date_debut)}</span>
      </div>
      {#if cours.progression.date_fin}
        <div class="detail-item">
          <span class="label">Terminé le</span>
          <span class="value">{formatDate(cours.progression.date_fin)}</span>
        </div>
      {/if}
      {#if cours.estimation_fin}
        <div class="detail-item">
          <span class="label">Fin estimée</span>
          <span class="value">{formatDate(cours.estimation_fin)}</span>
        </div>
      {/if}
    </div>
  {:else}
    <div class="no-progression">
      <p>Ce cours n'a pas encore été commencé</p>
      {#if cours.acces_autorise}
        <button on:click={startCourse} class="start-button">
          Commencer le cours
        </button>
      {:else}
        <button disabled class="start-button locked">
          Accès premium requis
        </button>
      {/if}
    </div>
  {/if}
  
  <div class="course-actions">
    <a href="/progression/cours/{cours.cours_id}" class="action-link">
      Voir détail
    </a>
    {#if cours.progression && !cours.progression.is_termine}
      <button class="continue-button" on:click={startCourse}>
        Continuer
      </button>
    {/if}
  </div>
</div>

<style>
  .course-progress-card {
    background: white;
    border-radius: 12px;
    padding: 25px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    transition: transform 0.2s, box-shadow 0.2s;
    border: 1px solid #e9ecef;
  }

  .course-progress-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 5px 20px rgba(0,0,0,0.15);
  }

  .course-header {
    margin-bottom: 15px;
  }

  .course-header h4 {
    margin: 0 0 10px 0;
    color: #2c3e50;
    font-size: 1.25rem;
  }

  .course-meta {
    display: flex;
    gap: 10px;
  }

  .type-badge, .premium-badge {
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
  }

  .type-badge {
    background: #e3f2fd;
    color: #1976d2;
  }

  .premium-badge {
    background: #fff3e0;
    color: #f57c00;
  }

  .course-description {
    margin-bottom: 20px;
    color: #6c757d;
    line-height: 1.5;
  }

  .progress-section {
    margin-bottom: 20px;
  }

  .progress-bar {
    height: 10px;
    background: #e9ecef;
    border-radius: 5px;
    overflow: hidden;
    margin-bottom: 10px;
  }

  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #4CAF50, #8BC34A);
    transition: width 0.3s ease;
  }

  .progress-info {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .status-badge {
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
  }

  .status-badge.termine {
    background: #e8f5e9;
    color: #2e7d32;
  }

  .status-badge.en_cours {
    background: #e3f2fd;
    color: #1976d2;
  }

  .status-badge.non_commence {
    background: #f5f5f5;
    color: #757575;
  }

  .course-details {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 15px;
    margin-bottom: 20px;
    padding: 15px;
    background: #f8f9fa;
    border-radius: 8px;
  }

  .detail-item {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .label {
    font-size: 0.85rem;
    color: #6c757d;
  }

  .value {
    font-size: 1rem;
    font-weight: 600;
    color: #2c3e50;
  }

  .no-progression {
    text-align: center;
    padding: 30px 20px;
    background: #f8f9fa;
    border-radius: 8px;
    margin-bottom: 20px;
  }

  .start-button {
    padding: 10px 20px;
    background: #3498db;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
    transition: background 0.2s;
  }

  .start-button:hover {
    background: #2980b9;
  }

  .start-button.locked {
    background: #95a5a6;
    cursor: not-allowed;
  }

  .course-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 20px;
    border-top: 1px solid #e9ecef;
  }

  .action-link {
    color: #3498db;
    text-decoration: none;
    font-weight: 600;
    transition: color 0.2s;
  }

  .action-link:hover {
    color: #2980b9;
    text-decoration: underline;
  }

  .continue-button {
    padding: 8px 16px;
    background: #2ecc71;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
    transition: background 0.2s;
  }

  .continue-button:hover {
    background: #27ae60;
  }
</style>