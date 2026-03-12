<script lang="ts">
  import { authStore } from '$lib/stores/auth';
  import { goto } from '$app/navigation';
  import type { RegisterForm } from '$lib/types';
  
  // Variables pour l'étape 1 (informations + code de connexion)
  let email = '';
  let username = '';
  let full_name = '';
  let loginCode = ''; // Code de connexion choisi par l'utilisateur
  let confirmLoginCode = ''; // Confirmation du code de connexion
  
  // Variables pour l'étape 2 (code email)
  let emailCode = ''; // Code reçu par email
  
  // Variables d'état
  let error = '';
  let isLoading = false;
  let currentStep = 1; // 1: Informations + code connexion, 2: Code email
  let isEmailCodeSent = false;
  
  // Fonction pour formater automatiquement les codes
  const formatCode = (value: string, target: string) => {
    const digits = value.replace(/\D/g, '');
    const formatted = digits.slice(0, 6);
    
    if (target === 'loginCode') {
      loginCode = formatted;
    } else if (target === 'confirmLoginCode') {
      confirmLoginCode = formatted;
    } else if (target === 'emailCode') {
      emailCode = formatted;
    }
  };
  
  // Étape 1: Saisir les informations et choisir un code de connexion
  const handleStep1Submit = async (e: Event) => {
    e.preventDefault();
    error = '';
    
    // Validation des champs
    if (!email || !email.includes('@')) {
      error = 'Veuillez entrer une adresse email valide';
      return;
    }
    
    if (!username.trim()) {
      error = 'Veuillez choisir un nom d\'utilisateur';
      return;
    }
    
    if (!/^\d{6}$/.test(loginCode)) {
      error = 'Le code de connexion doit contenir exactement 6 chiffres';
      return;
    }
    
    if (loginCode !== confirmLoginCode) {
      error = 'Les codes de connexion ne correspondent pas';
      return;
    }
    
    isLoading = true;
    
    // Initialiser l'inscription avec le code de connexion choisi
    const initResult = authStore.initRegistration({
      email,
      username: username.trim(),
      full_name: full_name.trim(),
      loginCode
    });
    
    if (!initResult.success) {
      error = initResult.error || "Erreur lors de l'initialisation";
      isLoading = false;
      return;
    }
    
    // Demander l'envoi du code par email
    const emailResult = await authStore.requestEmailCode();
    
    if (emailResult.success) {
      currentStep = 2;
      isEmailCodeSent = true;
    } else {
      error = emailResult.error || "Erreur lors de l'envoi du code par email";
    }
    
    isLoading = false;
  };
  
  // Étape 2: Saisir le code reçu par email
  const handleStep2Submit = async (e: Event) => {
    e.preventDefault();
    error = '';
    
    if (!/^\d{6}$/.test(emailCode)) {
      error = 'Le code de confirmation doit contenir exactement 6 chiffres';
      return;
    }
    
    isLoading = true;
    
    // Finaliser l'inscription avec le code reçu par email
    const result = await authStore.completeRegistration(emailCode);
    
    if (result.success) {
      // Rediriger vers la page d'accueil ou de bienvenue
      goto('/dashboard');
    } else {
      error = result.error || "Erreur lors de la finalisation de l'inscription";
    }
    
    isLoading = false;
  };
  
  // Renvoyer le code par email
  const handleResendCode = async () => {
    error = '';
    isLoading = true;
    
    const result = await authStore.resendEmailCode();
    
    if (!result.success) {
      error = result.error || "Erreur lors de l'envoi du code";
    } else {
      error = 'Un nouveau code a été envoyé à votre adresse email';
    }
    
    isLoading = false;
  };
  
  // Revenir à l'étape 1
  const goBackToStep1 = () => {
    currentStep = 1;
    emailCode = '';
    error = '';
  };
</script>

<div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-gray-100 py-12 px-4 sm:px-6 lg:px-8">
  <div class="max-w-md w-full">
    <div class="text-center mb-8">
      <h1 class="text-3xl font-bold text-gray-900">
        {#if currentStep === 1}
          Créer votre compte
        {:else}
          Confirmer votre email
        {/if}
      </h1>
      <p class="mt-2 text-gray-600">
        Préparez-vous aux concours du Burkina Faso
      </p>
      
      <!-- Indicateur d'étape -->
      <div class="mt-4 flex justify-center">
        <div class="flex items-center space-x-2">
          <div class="flex items-center">
            <div class="w-8 h-8 rounded-full flex items-center justify-center {currentStep >= 1 ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-400'}">
              1
            </div>
            <div class="ml-2 text-sm {currentStep >= 1 ? 'text-blue-600 font-medium' : 'text-gray-400'}">
              Informations
            </div>
          </div>
          <div class="w-8 h-0.5 bg-gray-300"></div>
          <div class="flex items-center">
            <div class="w-8 h-8 rounded-full flex items-center justify-center {currentStep === 2 ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-400'}">
              2
            </div>
            <div class="ml-2 text-sm {currentStep === 2 ? 'text-blue-600 font-medium' : 'text-gray-400'}">
              Confirmation
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="bg-white rounded-2xl shadow-xl p-8">
      {#if error}
        <div class="mb-6 p-4 {error.includes('envoyé') ? 'bg-green-50 text-green-700 border-green-200' : 'bg-red-50 text-red-700 border-red-200'} rounded-lg border">
          <div class="flex items-center">
            {#if error.includes('envoyé')}
              <svg class="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
            {:else}
              <svg class="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
              </svg>
            {/if}
            {error}
          </div>
        </div>
      {/if}
      
      {#if currentStep === 1}
        <!-- ÉTAPE 1: Informations + code de connexion -->
        <form on:submit={handleStep1Submit}>
          <div class="mb-6">
            <label for="email" class="block text-gray-700 mb-2 font-medium">
              Adresse email *
            </label>
            <input
              id="email"
              type="email"
              bind:value={email}
              required
              class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
              placeholder="exemple@email.com"
              disabled={isLoading}
            />
          </div>
          
          <div class="mb-6">
            <label for="username" class="block text-gray-700 mb-2 font-medium">
              Nom d'utilisateur *
            </label>
            <input
              id="username"
              type="text"
              bind:value={username}
              required
              class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
              placeholder="Choisissez un pseudo"
              disabled={isLoading}
            />
          </div>
          
          <div class="mb-6">
            <label for="full_name" class="block text-gray-700 mb-2 font-medium">
              Nom complet (optionnel)
            </label>
            <input
              id="full_name"
              type="text"
              bind:value={full_name}
              class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition"
              placeholder="Votre nom et prénom"
              disabled={isLoading}
            />
          </div>
          
          <div class="mb-6">
            <label for="loginCode" class="block text-gray-700 mb-2 font-medium">
              Code de connexion *
            </label>
            <div class="text-sm text-gray-500 mb-2">
              Choisissez un code à 6 chiffres que vous utiliserez pour vous connecter
            </div>
            <input
              id="loginCode"
              type="number"
              value={loginCode}
              on:input={(e) => formatCode((e.target as HTMLInputElement).value, 'loginCode')}
              required
              maxlength="6"
              pattern="[0-9]{6}"
              title="6 chiffres requis"
              class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition text-center tracking-widest text-xl"
              placeholder="000000"
              disabled={isLoading}
            />
          </div>
          
          <div class="mb-8">
            <label for="confirmLoginCode" class="block text-gray-700 mb-2 font-medium">
              Confirmer le code de connexion *
            </label>
            <input
              id="confirmLoginCode"
              type="number"
              value={confirmLoginCode}
              on:input={(e) => formatCode((e.target as HTMLInputElement).value, 'confirmLoginCode')}
              required
              maxlength="6"
              inputmode="numeric"
              pattern="[0-9]{6}"
              title="6 chiffres requis"
              class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition text-center tracking-widest text-xl"
              placeholder="000000"
              disabled={isLoading}
            />
          </div>
          
          <div class="mb-6">
            <div class="flex items-center">
              <input
                id="terms"
                type="checkbox"
                required
                class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                disabled={isLoading}
              />
              <label for="terms" class="ml-2 text-gray-600 text-sm">
                J'accepte les <a href="/terms" class="text-blue-600 hover:underline">conditions d'utilisation</a> et la <a href="/privacy" class="text-blue-600 hover:underline">politique de confidentialité</a>
              </label>
            </div>
          </div>
          
          <button
            type="submit"
            class="w-full bg-gradient-to-r from-blue-600 to-blue-700 text-white py-3 px-4 rounded-xl font-semibold hover:from-blue-700 hover:to-blue-800 transition-all duration-300 shadow-md hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={isLoading}
          >
            {#if isLoading}
              <span class="flex items-center justify-center">
                <svg
                  class="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    class="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    stroke-width="4"
                  />
                  <path
                    class="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
                  />
                </svg>
                Envoi du code...
              </span>
            {:else}
              <span>Continuer →</span>
            {/if}
          </button>
          
          <div class="mt-6 text-center">
            <p class="text-gray-600">
              Déjà inscrit ?{' '}
              <a href="/auth/login" class="text-blue-600 font-semibold hover:underline">
                Connectez-vous ici
              </a>
            </p>
          </div>
        </form>
      
      {:else}
        <!-- ÉTAPE 2: Code de confirmation par email -->
        <div class="text-center mb-6">
          <div class="w-16 h-16 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
              <path d="M2.003 5.884L10 9.882l7.997-3.998A2 2 0 0016 4H4a2 2 0 00-1.997 1.884z"/>
              <path d="M18 8.118l-8 4-8-4V14a2 2 0 002 2h12a2 2 0 002-2V8.118z"/>
            </svg>
          </div>
          <h2 class="text-xl font-semibold text-gray-900">Vérifiez votre email</h2>
          <p class="text-gray-600 mt-2">
            Nous avons envoyé un code à 6 chiffres à <strong>{email}</strong>
          </p>
          <p class="text-sm text-gray-500 mt-1">
            Saisissez-le ci-dessous pour finaliser votre inscription
          </p>
        </div>
        
        <form on:submit={handleStep2Submit}>
          <div class="mb-6">
            <label for="emailCode" class="block text-gray-700 mb-2 font-medium">
              Code de confirmation *
            </label>
            <input
              id="emailCode"
              type="number"
              value={emailCode}
              on:input={(e) => formatCode((e.target as HTMLInputElement).value, 'emailCode')}
              required
              maxlength="6"
              inputmode="numeric"
              pattern="[0-9]{6}"
              title="6 chiffres requis"
              class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition text-center tracking-widest text-xl"
              placeholder="000000"
              disabled={isLoading}
            />
            <p class="text-sm text-gray-500 mt-2">
              Code à 6 chiffres reçu par email
            </p>
          </div>
          
          <button
            type="submit"
            class="w-full bg-gradient-to-r from-green-600 to-green-700 text-white py-3 px-4 rounded-xl font-semibold hover:from-green-700 hover:to-green-800 transition-all duration-300 shadow-md hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed mb-4"
            disabled={isLoading}
          >
            {#if isLoading}
              <span class="flex items-center justify-center">
                <svg
                  class="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    class="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    stroke-width="4"
                  />
                  <path
                    class="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
                  />
                </svg>
                Finalisation...
              </span>
            {:else}
              <span>Finaliser l'inscription</span>
            {/if}
          </button>
          
          <div class="flex space-x-4">
            <button
              type="button"
              on:click={handleResendCode}
              class="flex-1 bg-gray-100 text-gray-700 py-2 px-4 rounded-xl font-medium hover:bg-gray-200 transition disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={isLoading}
            >
              Renvoyer le code
            </button>
            
            <button
              type="button"
              on:click={goBackToStep1}
              class="flex-1 bg-gray-100 text-gray-700 py-2 px-4 rounded-xl font-medium hover:bg-gray-200 transition disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={isLoading}
            >
              Modifier les informations
            </button>
          </div>
          
          <div class="mt-6 pt-6 border-t border-gray-200">
            <p class="text-sm text-gray-500 text-center">
              Vous ne recevez pas le code ?
            </p>
            <ul class="mt-2 text-sm text-gray-500 space-y-1">
              <li class="flex items-center justify-center">
                <svg class="w-4 h-4 text-yellow-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/>
                </svg>
                Vérifiez votre dossier spam/courriers indésirables
              </li>
              <li class="flex items-center justify-center">
                <svg class="w-4 h-4 text-yellow-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/>
                </svg>
                Assurez-vous d'avoir saisi le bon email
              </li>
            </ul>
          </div>
        </form>
      {/if}
      
      <div class="mt-8 pt-6 border-t border-gray-200">
        <p class="text-sm text-gray-500 text-center">
          En créant un compte, vous accédez à :
        </p>
        <ul class="mt-2 text-sm text-gray-500 space-y-1">
          <li class="flex items-center">
            <svg class="w-4 h-4 text-green-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/>
            </svg>
            Sujets officiels des concours
          </li>
          <li class="flex items-center">
            <svg class="w-4 h-4 text-green-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/>
            </svg>
            Tests de niveau personnalisés
          </li>
          <li class="flex items-center">
            <svg class="w-4 h-4 text-green-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/>
            </svg>
            Suivi de votre progression
          </li>
        </ul>
      </div>
    </div>
  </div>
</div>