<script lang="ts">
  import { authStore } from '$lib/stores/auth';
  import { goto } from '$app/navigation';
  
  let email = '';
  let code = '';
  let error = '';
  let isLoading = false;
  
  $: isCodeValid = /^\d{6}$/.test(code);
  
  const handleSubmit = async (e: Event) => {
    e.preventDefault();
    
    // Vérification renforcée
    if (!isCodeValid) {
      console.warn('Tentative de soumission avec code invalide :', code);
      return;
    }
    
    console.log('Valeur de code avant envoi :', JSON.stringify(code), 'type:', typeof code);
    
    isLoading = true;
    error = '';
    
    const result = await authStore.login(email, code);
    
    if (result.success) {
      goto('/progression_index');
    } else {
      error = result.error || 'Échec de connexion. Vérifiez vos identifiants.';
    }
    
    isLoading = false;
  };
  
  const formatCode = (value: string) => {
    code = value.replace(/\D/g, '').slice(0, 6);
  };
</script>

<main class="min-h-screen bg-gradient-to-b from-white to-gray-50 py-20">
  <div class="container mx-auto px-6 lg:px-8">
    <div class="max-w-md mx-auto">
      <div class="text-center mb-12">
        <h1 class="text-4xl lg:text-5xl font-bold text-gray-900 mb-4">
          Accédez à votre <span class="text-blue-600">Espace</span>
        </h1>
        <p class="text-gray-600 text-lg">
          Connectez-vous pour accéder à votre préparation personnalisée
        </p>
      </div>
      
      <div class="bg-white rounded-2xl shadow-xl p-8 border border-gray-200">        
        {#if error}
          <div class="mb-6 p-4 bg-red-50 border-l-4 border-red-500 text-red-700 rounded">
            <div class="flex">
              <div class="flex-shrink-0">
                <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
                </svg>
              </div>
              <div class="ml-3">
                <p class="text-sm font-medium">{error}</p>
              </div>
            </div>
          </div>
        {/if}
        
        <form on:submit={handleSubmit} novalidate>
          <div class="mb-6">
            <label for="email" class="block text-gray-700 font-medium mb-2">
              Nom d'utilisateur ou Email
            </label>
            <input
              id="email"
              type="text"
              bind:value={email}
              required
              class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-300"
              disabled={isLoading}
              placeholder="ex: john.doe@email.com"
            />
          </div>
          
          <div class="mb-8">
            <label for="code" class="block text-gray-700 font-medium mb-2">
              Code d'accès à 6 chiffres
            </label>
            <div class="relative">
              <input
                id="code"
                type="text"
                inputmode="numeric"
                pattern="\d{6}"
                maxlength="6"
                value={code}
                on:input={(e) => formatCode(e.currentTarget.value)}
                required
                class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-center text-2xl tracking-widest font-bold transition-all duration-300"
                disabled={isLoading}
                placeholder="000000"
              />
              <div class="absolute right-3 top-1/2 transform -translate-y-1/2">
                <div class="text-sm text-gray-500 bg-gray-100 px-2 py-1 rounded">
                  {code.length}/6
                </div>
              </div>
            </div>
            <p class="mt-2 text-sm text-gray-500">
              Entrez le code à 6 chiffres que vous avez reçu lors de votre inscription
            </p>
          </div>
          
          <button
            type="submit"
            class="w-full px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-0.5 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
            disabled={isLoading || !isCodeValid}
          >
            {#if isLoading}
              <div class="flex items-center justify-center">
                <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Connexion en cours...
              </div>
            {:else}
              Se connecter
            {/if}
          </button>
        </form>
        
        <div class="mt-8 pt-6 border-t border-gray-200">
          <div class="space-y-4">
            <div class="text-center">
              <a href="/auth/register" class="text-blue-600 hover:text-blue-700 font-medium hover:underline transition-colors duration-300">
                Créer un compte
              </a>
            </div>
            <div class="text-center">
              <a href="/auth/forgot-code" class="text-gray-600 hover:text-gray-900 hover:underline transition-colors duration-300">
                <div class="flex items-center justify-center space-x-2">
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"/>
                  </svg>
                  <span>Code oublié ?</span>
                </div>
              </a>
            </div>
            <div class="text-center">
              <a href="/" class="text-blue-600 hover:text-blue-700 font-medium hover:underline transition-colors duration-300">
                Retour à l'Acceuil
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</main>