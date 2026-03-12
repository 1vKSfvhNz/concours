<script lang="ts">
  import { onMount } from 'svelte';
  import { authStore } from '$lib/stores/auth';
  import { goto } from '$app/navigation';
  import { get } from 'svelte/store'; // Import nécessaire pour lire la valeur du store

  onMount(() => {
    // Vérifier l'état d'authentification au montage
    if (get(authStore)?.isAuthenticated) {
     goto('/progression_index');
    }

    // S'abonner aux changements du store pour rediriger si l'utilisateur se connecte
    const unsubscribe = authStore.subscribe(($authStore) => {
      if ($authStore?.isAuthenticated) {
       goto('/progression_index');
      }
    });

    // Nettoyer l'abonnement lors du démontage du composant
    return () => unsubscribe();
  });
  
  const features = [
    {
      icon: '🎯',
      title: 'Sujets Officiels',
      description: 'Accédez aux annales des concours directs et professionnels du Burkina Faso.'
    },
    {
      icon: '📊',
      title: 'Tests de Niveau',
      description: 'Évaluez vos compétences avec des tests adaptés à chaque type de concours.'
    },
    {
      icon: '📈',
      title: 'Suivi de Progression',
      description: 'Visualisez votre amélioration grâce à des statistiques détaillées.'
    }
  ];

  const testimonials = [
    {
      content: 'Grâce à cette plateforme, j\'ai réussi le concours d\'entrée à l\'ENA. Les sujets étaient parfaitement conformes.',
      author: 'Kader S.',
      role: 'Élève-Fonctionnaire'
    },
    {
      content: 'Les tests de niveau m\'ont permis d\'identifier mes faiblesses et de mieux me préparer.',
      author: 'Aïcha T.',
      role: 'Candidate au concours professionnel'
    },
    {
      content: 'Outil indispensable pour tout candidat sérieux. Les analyses sont très précises.',
      author: 'Jean B.',
      role: 'Enseignant en prépa concours'
    }
  ];

  const handleGetStarted = () => {
    const auth = get(authStore);

    if (auth?.isAuthenticated) {
      goto('/progression_index');
    } else {
      goto('/auth/register');
    }
  };

  const handlePractice = () => {
    goto('/tests');
  };

  const handleLogin = () => {
    goto('/auth/login');
  };
</script>

<main class="min-h-screen bg-gradient-to-b from-white to-gray-50">
  <section class="relative overflow-hidden pt-20 pb-32">
    <div class="container mx-auto px-6 lg:px-8">
      <div class="text-center">
        <h1 class="text-5xl lg:text-7xl font-bold text-gray-900 mb-6 tracking-tight">
          Réussissez vos <span class="text-blue-600">Concours</span>
        </h1>
        <p class="text-xl lg:text-2xl text-gray-600 max-w-3xl mx-auto mb-10">
          Plateforme de préparation aux concours directs et professionnels du Burkina Faso. 
          Tests, annales et suivi personnalisé.
        </p>
        <div class="flex flex-col sm:flex-row gap-4 justify-center items-center">
          <button 
            on:click={handleGetStarted}
            class="px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 text-lg"
          >
            <!-- Utiliser $authStore ici pour la réactivité -->
            { $authStore?.isAuthenticated ? 'Tableau de Bord' : 'Commencer Gratuitement' }
          </button>
          <button 
            on:click={handlePractice}
            class="px-8 py-4 bg-white hover:bg-gray-50 text-blue-600 font-semibold rounded-xl border-2 border-blue-600 transition-all duration-300 text-lg"
          >
            Faire un Test
          </button>
          {#if !$authStore?.isAuthenticated}
            <button 
              on:click={handleLogin}
              class="px-8 py-4 bg-gray-800 hover:bg-gray-900 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 text-lg"
            >
              Se connecter
            </button>
          {/if}
        </div>
      </div>
      
      <div class="mt-20 relative">
        <div class="relative z-10 bg-white rounded-2xl shadow-2xl p-6 lg:p-8 border border-gray-200 max-w-4xl mx-auto">
          <div class="flex items-center justify-center space-x-4 mb-6">
            <div class="w-3 h-3 bg-red-500 rounded-full"></div>
            <div class="w-3 h-3 bg-yellow-500 rounded-full"></div>
            <div class="w-3 h-3 bg-green-500 rounded-full"></div>
          </div>
          <div class="text-center">
            <h3 class="text-2xl font-bold text-gray-800 mb-4">Interface de Test</h3>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div class="bg-blue-50 p-4 rounded-lg">
                <div class="text-blue-600 font-bold text-lg mb-2">Concours Direct</div>
                <div class="space-y-2">
                  <div class="h-2 bg-blue-200 rounded"></div>
                  <div class="h-2 bg-blue-200 rounded w-3/4"></div>
                </div>
              </div>
              <div class="bg-green-50 p-4 rounded-lg">
                <div class="text-green-600 font-bold text-lg mb-2">Score</div>
                <div class="flex items-center justify-center">
                  <div class="text-3xl font-bold text-green-600">78%</div>
                </div>
              </div>
              <div class="bg-purple-50 p-4 rounded-lg">
                <div class="text-purple-600 font-bold text-lg mb-2">Progression</div>
                <div class="flex space-x-1">
                  <div class="h-8 w-4 bg-purple-300 rounded-t"></div>
                  <div class="h-12 w-4 bg-purple-400 rounded-t"></div>
                  <div class="h-10 w-4 bg-purple-300 rounded-t"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="absolute -top-6 -left-6 w-32 h-32 bg-blue-100 rounded-full opacity-50"></div>
        <div class="absolute -bottom-8 -right-8 w-40 h-40 bg-purple-100 rounded-full opacity-50"></div>
      </div>
    </div>
  </section>

  <section class="py-20 bg-white">
    <div class="container mx-auto px-6 lg:px-8">
      <div class="text-center mb-16">
        <h2 class="text-4xl lg:text-5xl font-bold text-gray-900 mb-4">
          Préparation <span class="text-blue-600">Optimale</span>
        </h2>
        <p class="text-gray-600 text-lg max-w-2xl mx-auto">
          Tout pour votre réussite aux concours administratifs et professionnels
        </p>
      </div>
      
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
        {#each features as feature}
          <div class="bg-gray-50 hover:bg-white rounded-2xl p-8 border border-gray-200 transition-all duration-300 hover:shadow-xl hover:border-blue-200 hover:-translate-y-2">
            <div class="text-4xl mb-4">{feature.icon}</div>
            <h3 class="text-xl font-bold text-gray-900 mb-3">{feature.title}</h3>
            <p class="text-gray-600">{feature.description}</p>
          </div>
        {/each}
      </div>
    </div>
  </section>

  <section class="py-20">
    <div class="container mx-auto px-6 lg:px-8">
      <div class="bg-gradient-to-r from-blue-500 to-purple-600 rounded-3xl p-12 text-center text-white">
        {#if $authStore?.isAuthenticated}
          <h2 class="text-4xl lg:text-5xl font-bold mb-6">
            Continuez votre progression
          </h2>
          <p class="text-xl mb-10 max-w-2xl mx-auto opacity-90">
            Accédez à votre tableau de bord pour suivre vos progrès et passer de nouveaux examens
          </p>
          <div class="flex flex-col sm:flex-row gap-4 justify-center">
            <button 
              on:click={() => goto('/progression')}
              class="px-10 py-4 bg-white text-blue-600 hover:bg-gray-100 font-bold rounded-xl text-lg transition-all duration-300 transform hover:scale-105"
            >
              Tableau de Bord
            </button>
            <button 
              on:click={() => goto('/examen')}
              class="px-10 py-4 bg-transparent border-2 border-white hover:bg-white/10 font-bold rounded-xl text-lg transition-all duration-300"
            >
              Nouvel Examen
            </button>
          </div>
        {:else}
          <h2 class="text-4xl lg:text-5xl font-bold mb-6">
            Prêt à réussir vos concours ?
          </h2>
          <p class="text-xl mb-10 max-w-2xl mx-auto opacity-90">
            Rejoignez des milliers de candidats qui préparent leurs concours avec nous
          </p>
          <div class="flex flex-col sm:flex-row gap-4 justify-center">
            <button 
              on:click={handleGetStarted}
              class="px-10 py-4 bg-white text-blue-600 hover:bg-gray-100 font-bold rounded-xl text-lg transition-all duration-300 transform hover:scale-105"
            >
              S'inscrire
            </button>
            <button 
              on:click={handleLogin}
              class="px-10 py-4 bg-transparent border-2 border-white hover:bg-white/10 font-bold rounded-xl text-lg transition-all duration-300"
            >
              Se connecter
            </button>
          </div>
          <p class="mt-8 text-blue-100">
            Accès gratuit aux premiers tests • Annales complètes disponibles
          </p>
        {/if}
      </div>
    </div>
  </section>
</main>
