<script lang="ts">
  export let activities: any[] = [];
  
  const formatTimeAgo = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
    
    if (diffHours < 24) {
      return `Il y a ${diffHours} heure${diffHours > 1 ? 's' : ''}`;
    } else {
      return `Il y a ${diffDays} jour${diffDays > 1 ? 's' : ''}`;
    }
  };
</script>

<div class="activity-feed">
  {#each activities as activity}
    <div class="activity-item">
      <div class="activity-icon">
        {activity.icon}
      </div>
      <div class="activity-content">
        <div class="activity-title">
          {activity.titre}
        </div>
        <div class="activity-details">
          {#if activity.type === 'cours'}
            <div class="progress-bar">
              <div 
                class="progress-fill" 
                style={`width: ${activity.pourcentage}%;`}
              ></div>
            </div>
            <span class="progress-text">{activity.pourcentage}% terminé</span>
          {:else}
            <div class="score">
              Score: <strong>{activity.score}/{activity.totalQuestions}</strong>
            </div>
          {/if}
        </div>
        <div class="activity-time">
          {formatTimeAgo(activity.date)}
        </div>
      </div>
    </div>
  {:else}
    <div class="no-activities">
      <p>Aucune activité récente</p>
    </div>
  {/each}
</div>

<style>
  .activity-feed {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }
  
  .activity-item {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    padding: 1rem;
    background: var(--color-bg-secondary);
    border-radius: 8px;
    transition: background-color 0.2s;
  }
  
  .activity-item:hover {
    background: var(--color-bg-hover);
  }
  
  .activity-icon {
    font-size: 1.5rem;
    min-width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  }
  
  .activity-content {
    flex: 1;
  }
  
  .activity-title {
    font-weight: 500;
    margin-bottom: 0.5rem;
    color: var(--color-text-primary);
  }
  
  .activity-details {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 0.5rem;
  }
  
  .progress-bar {
    flex: 1;
    height: 6px;
    background: var(--color-border);
    border-radius: 3px;
    overflow: hidden;
    max-width: 200px;
  }
  
  .progress-fill {
    height: 100%;
    background: var(--color-success);
    border-radius: 3px;
  }
  
  .progress-text {
    font-size: 0.875rem;
    color: var(--color-text-secondary);
    white-space: nowrap;
  }
  
  .score {
    font-size: 0.875rem;
    color: var(--color-text-secondary);
  }
  
  .score strong {
    color: var(--color-primary);
  }
  
  .activity-time {
    font-size: 0.75rem;
    color: var(--color-text-tertiary);
  }
  
  .no-activities {
    text-align: center;
    padding: 2rem;
    color: var(--color-text-secondary);
  }
</style>