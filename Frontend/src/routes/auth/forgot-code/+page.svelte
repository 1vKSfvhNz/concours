<script lang="ts">
  import { authStore } from '$lib/stores/auth';
  import { goto } from '$app/navigation';

  // États du formulaire
  let email = '';
  let resetCode = '';
  let newLoginCode = '';
  let confirmNewCode = '';

  // États généraux
  let step: 'request' | 'reset' = 'request';
  let isLoading = false;
  let error = '';
  let message = '';
  let attemptsRemaining: number | undefined;

  // Validation en temps réel
  let emailValid = false;
  let resetCodeValid = false;
  let newCodeValid = false;
  let confirmCodeValid = false;

  // Champ email touché ? (pour afficher l'erreur seulement après blur)
  let emailTouched = false;

  $: emailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  $: resetCodeValid = /^\d{6}$/.test(resetCode);
  $: newCodeValid = /^\d{6}$/.test(newLoginCode);
  $: confirmCodeValid = newLoginCode === confirmNewCode && newLoginCode !== '';

  /**
   * Étape 1 : Demande d'envoi du code
   */
  const handleRequestReset = async (e: Event) => {
    e.preventDefault();
    
    // Validation supplémentaire (sécurité)
    if (!emailValid) {
      error = 'Veuillez saisir une adresse email valide.';
      return;
    }

    isLoading = true;
    error = '';
    message = '';

    try {
      const result = await authStore.requestPasswordReset(email);
      
      if (result.success) {
        step = 'reset';
        message = result.message || 'Code envoyé par email.';
        attemptsRemaining = result.attempts_remaining;
      } else {
        error = result.error || 'Aucun compte trouvé avec cet email.';
      }
    } catch (err) {
      error = 'Une erreur est survenue. Veuillez réessayer.';
    } finally {
      isLoading = false;
    }
  };

  /**
   * Renvoi d'un nouveau code (depuis l'étape 2)
   */
  const handleResendCode = async () => {
    isLoading = true;
    error = '';
    message = '';

    try {
      const result = await authStore.resendPasswordResetCode(email);
      
      if (result.success) {
        message = result.message || 'Nouveau code envoyé.';
        attemptsRemaining = result.attempts_remaining;
        resetCode = ''; // Efface l'ancien code saisi
      } else {
        error = result.error || 'Impossible de renvoyer le code.';
      }
    } catch (err) {
      error = 'Une erreur est survenue.';
    } finally {
      isLoading = false;
    }
  };

  /**
   * Étape 2 : Réinitialisation du code de connexion
   */
  const handleResetPassword = async (e: Event) => {
    e.preventDefault();
    
    if (!resetCodeValid) {
      error = 'Le code de réinitialisation doit comporter 6 chiffres.';
      return;
    }
    if (!newCodeValid) {
      error = 'Le nouveau code doit comporter 6 chiffres.';
      return;
    }
    if (!confirmCodeValid) {
      error = 'Les nouveaux codes ne correspondent pas.';
      return;
    }

    isLoading = true;
    error = '';
    message = '';

    try {
      const result = await authStore.resetPassword(email, resetCode, newLoginCode);
      
      if (result.success) {
        // Succès → redirection vers la page de connexion avec un message
        goto('/auth/login?reset=success');
      } else {
        error = result.error || 'Échec de la réinitialisation. Vérifiez votre code.';
      }
    } catch (err) {
      error = 'Une erreur est survenue.';
    } finally {
      isLoading = false;
    }
  };

  /**
   * Retour à l'étape 1 (changement d'email)
   */
  const backToRequest = () => {
    step = 'request';
    error = '';
    message = '';
    resetCode = '';
    newLoginCode = '';
    confirmNewCode = '';
  };

  /**
   * Navigation vers la page de connexion
   */
  const goToLogin = () => {
    goto('/auth/login');
  };
</script>

<main class="min-h-screen bg-gradient-to-b from-white to-gray-50 py-20">
  <div class="container mx-auto px-6 lg:px-8">
    <div class="max-w-lg mx-auto">
      <div class="text-center mb-12">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-blue-100 rounded-full mb-6">
          <svg class="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"/>
          </svg>
        </div>
        <h1 class="text-4xl lg:text-5xl font-bold text-gray-900 mb-4">
          Code <span class="text-blue-600">perdu ?</span>
        </h1>
        <p class="text-gray-600 text-lg">
          {#if step === 'request'}
            Entrez votre email pour recevoir un code de réinitialisation
          {:else}
            Saisissez le code reçu et votre nouveau code
          {/if}
        </p>
      </div>

      <!-- Étape 1 : Demande de code -->
      {#if step === 'request'}
        <div class="bg-white rounded-2xl shadow-xl p-8 border border-gray-200 mb-8">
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

          <form on:submit={handleRequestReset}>
            <div class="mb-6">
              <label for="email" class="block text-gray-700 font-medium mb-2">
                Adresse email
              </label>
              <div class="relative">
                <input
                  id="email"
                  type="email"
                  bind:value={email}
                  on:blur={() => emailTouched = true}
                  required
                  class="w-full px-4 py-3 border rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-300
                    {emailTouched && !emailValid ? 'border-red-500 bg-red-50' : 'border-gray-300'}"
                  disabled={isLoading}
                  placeholder="votre@email.com"
                />
                {#if emailTouched && !emailValid && email.length > 0}
                  <div class="absolute inset-y-0 right-0 flex items-center pr-3">
                    <svg class="h-5 w-5 text-red-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/>
                    </svg>
                  </div>
                {:else if emailValid}
                  <div class="absolute inset-y-0 right-0 flex items-center pr-3">
                    <svg class="h-5 w-5 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
                    </svg>
                  </div>
                {/if}
              </div>
              {#if emailTouched && !emailValid && email.length > 0}
                <p class="mt-1 text-xs text-red-600">
                  Format d'email invalide (exemple: nom@domaine.com)
                </p>
              {/if}
            </div>
            
            <button
              type="submit"
              class="w-full px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-0.5 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
              disabled={isLoading || !emailValid}
            >
              {#if isLoading}
                <div class="flex items-center justify-center">
                  <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Envoi en cours...
                </div>
              {:else}
                Envoyer le code de réinitialisation
              {/if}
            </button>
          </form>
        </div>

      <!-- Étape 2 : Saisie du code et du nouveau code (inchangée) -->
      {:else}
        <div class="bg-white rounded-2xl shadow-xl p-8 border border-gray-200 mb-8">
          <!-- Message de succès pour le code envoyé -->
          {#if message}
            <div class="mb-6 p-4 bg-green-50 border-l-4 border-green-500 text-green-700 rounded">
              <div class="flex">
                <div class="flex-shrink-0">
                  <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
                  </svg>
                </div>
                <div class="ml-3">
                  <p class="text-sm font-medium">{message}</p>
                </div>
              </div>
            </div>
          {/if}

          <!-- Affichage des tentatives restantes -->
          {#if attemptsRemaining !== undefined}
            <div class="mb-4 text-sm text-gray-600">
              Tentatives restantes : <span class="font-semibold">{attemptsRemaining}</span>
            </div>
          {/if}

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

          <form on:submit={handleResetPassword}>
            <!-- Code de réinitialisation reçu par email -->
            <div class="mb-4">
              <label for="resetCode" class="block text-gray-700 font-medium mb-2">
                Code de réinitialisation
              </label>
              <input
                id="resetCode"
                type="text"
                bind:value={resetCode}
                maxlength="6"
                placeholder="6 chiffres"
                class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-300"
                disabled={isLoading}
              />
              <p class="mt-1 text-xs text-gray-500">
                Code à 6 chiffres reçu par email
              </p>
            </div>

            <!-- Nouveau code de connexion -->
            <div class="mb-4">
              <label for="newLoginCode" class="block text-gray-700 font-medium mb-2">
                Nouveau code de connexion
              </label>
              <input
                id="newLoginCode"
                type="text"
                bind:value={newLoginCode}
                maxlength="6"
                placeholder="6 chiffres"
                class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-300"
                disabled={isLoading}
              />
            </div>

            <!-- Confirmation du nouveau code -->
            <div class="mb-6">
              <label for="confirmNewCode" class="block text-gray-700 font-medium mb-2">
                Confirmer le nouveau code
              </label>
              <input
                id="confirmNewCode"
                type="text"
                bind:value={confirmNewCode}
                maxlength="6"
                placeholder="6 chiffres"
                class="w-full px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-300"
                disabled={isLoading}
              />
            </div>

            <div class="flex flex-col gap-3">
              <button
                type="submit"
                class="w-full px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-0.5 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
                disabled={isLoading || !resetCodeValid || !newCodeValid || !confirmCodeValid}
              >
                {#if isLoading}
                  <div class="flex items-center justify-center">
                    <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                      <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Réinitialisation...
                  </div>
                {:else}
                  Réinitialiser mon code
                {/if}
              </button>

              <!-- Bouton pour renvoyer un nouveau code -->
              <button
                type="button"
                on:click={handleResendCode}
                class="w-full px-8 py-3 bg-gray-100 hover:bg-gray-200 text-gray-700 font-semibold rounded-xl border border-gray-300 transition-all duration-300"
                disabled={isLoading}
              >
                Renvoyer un nouveau code
              </button>

              <!-- Retour à l'étape 1 (changer d'email) -->
              <button
                type="button"
                on:click={backToRequest}
                class="text-blue-600 hover:text-blue-700 text-sm font-medium hover:underline transition-colors"
              >
                ← Utiliser une autre adresse email
              </button>
            </div>
          </form>
        </div>
      {/if}

      <!-- Lien retour connexion -->
      <div class="text-center">
        <button
          on:click={goToLogin}
          class="inline-flex items-center text-gray-600 hover:text-gray-900 hover:underline transition-colors duration-300"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
          </svg>
          Retour à la page de connexion
        </button>
      </div>
    </div>
  </div>
</main>