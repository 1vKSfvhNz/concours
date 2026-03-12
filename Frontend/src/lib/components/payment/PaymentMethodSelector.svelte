<script lang="ts">
  export let selectedMethod: string = 'card';
  export let onSelect: (method: string) => void = () => {};

  const paymentMethods = [
    {
      id: 'card',
      name: 'Carte bancaire',
      description: 'Visa, MasterCard, Carte locale',
      icon: '💳',
      color: 'border-blue-200 bg-blue-50 hover:bg-blue-100',
      selectedColor: 'border-blue-500 bg-blue-100 ring-2 ring-blue-200',
      iconBg: 'bg-blue-100'
    },
    {
      id: 'orange_money',
      name: 'Orange Money',
      description: 'Paiement par mobile money',
      icon: '🟠',
      color: 'border-orange-200 bg-orange-50 hover:bg-orange-100',
      selectedColor: 'border-orange-500 bg-orange-100 ring-2 ring-orange-200',
      iconBg: 'bg-orange-100'
    },
    {
      id: 'moov_money',
      name: 'Moov Money',
      description: 'Paiement par mobile money',
      icon: '🔵',
      color: 'border-blue-200 bg-blue-50 hover:bg-blue-100',
      selectedColor: 'border-blue-500 bg-blue-100 ring-2 ring-blue-200',
      iconBg: 'bg-blue-100'
    },
    {
      id: 'wave',
      name: 'Wave',
      description: 'Paiement mobile',
      icon: '🐧',
      color: 'border-green-200 bg-green-50 hover:bg-green-100',
      selectedColor: 'border-green-500 bg-green-100 ring-2 ring-green-200',
      iconBg: 'bg-green-100'
    }
  ];

  const handleSelect = (methodId: string) => {
    selectedMethod = methodId;
    onSelect(methodId);
  };
</script>

<div class="space-y-4">
  {#each paymentMethods as method}
    <div
      class={`cursor-pointer border-2 rounded-lg p-4 transition-all ${
        selectedMethod === method.id ? method.selectedColor : method.color
      }`}
      on:click={() => handleSelect(method.id)}
      on:keydown={(e) => e.key === 'Enter' && handleSelect(method.id)}
      tabindex="0"
      role="radio"
      aria-checked={selectedMethod === method.id}
    >
      <div class="flex items-center">
        <!-- Icône -->
        <div class={`h-12 w-12 rounded-lg flex items-center justify-center text-2xl ${method.iconBg} mr-4`}>
          {method.icon}
        </div>
        
        <!-- Informations -->
        <div class="flex-1">
          <div class="flex items-center justify-between">
            <h4 class="font-semibold text-gray-900">{method.name}</h4>
            <div class="flex items-center">
              {#if selectedMethod === method.id}
                <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
              {:else}
                <div class="h-5 w-5 border-2 border-gray-300 rounded-full"></div>
              {/if}
            </div>
          </div>
          <p class="text-sm text-gray-600 mt-1">{method.description}</p>
        </div>
      </div>
    </div>
  {/each}

  <!-- Informations de sécurité -->
  <div class="mt-6 p-4 bg-gray-50 rounded-lg">
    <div class="flex items-start">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M2.166 4.999A11.954 11.954 0 0010 1.944 11.954 11.954 0 0017.834 5c.11.65.166 1.32.166 2.001 0 5.225-3.34 9.67-8 11.317C5.34 16.67 2 12.225 2 7c0-.682.057-1.35.166-2.001zm11.541 3.708a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
      </svg>
      <div>
        <p class="text-sm text-gray-700 font-medium">Paiement sécurisé</p>
        <p class="text-xs text-gray-600">
          Toutes vos informations de paiement sont cryptées et sécurisées. Nous ne stockons jamais les détails de votre carte.
        </p>
      </div>
    </div>
  </div>

  <!-- Champs de carte (visible uniquement pour carte bancaire) -->
  {#if selectedMethod === 'card'}
    <div class="mt-4 space-y-4">
      <div>
        <!-- svelte-ignore a11y_label_has_associated_control -->
        <label class="block text-sm font-medium text-gray-700 mb-1">Numéro de carte</label>
        <input
          type="text"
          placeholder="1234 5678 9012 3456"
          class="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500"
        />
      </div>
      
      <div class="grid grid-cols-2 gap-4">
        <div>
          <!-- svelte-ignore a11y_label_has_associated_control -->
          <label class="block text-sm font-medium text-gray-700 mb-1">Date d'expiration</label>
          <input
            type="text"
            placeholder="MM/AA"
            class="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500"
          />
        </div>
        
        <div>
          <!-- svelte-ignore a11y_label_has_associated_control -->
          <label class="block text-sm font-medium text-gray-700 mb-1">Code CVC</label>
          <input
            type="text"
            placeholder="123"
            class="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500"
          />
        </div>
      </div>
      
      <div>
        <!-- svelte-ignore a11y_label_has_associated_control -->
        <label class="block text-sm font-medium text-gray-700 mb-1">Nom sur la carte</label>
        <input
          type="text"
          placeholder="John Doe"
          class="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500"
        />
      </div>
      
      <div class="flex items-center">
        <input
          type="checkbox"
          id="saveCard"
          class="h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
        />
        <label for="saveCard" class="ml-2 text-sm text-gray-700">
          Enregistrer cette carte pour les paiements futurs
        </label>
      </div>
    </div>
  {:else if selectedMethod === 'orange_money' || selectedMethod === 'moov_money'}
    <div class="mt-4 space-y-4">
      <div>
        <!-- svelte-ignore a11y_label_has_associated_control -->
        <label class="block text-sm font-medium text-gray-700 mb-1">Numéro de téléphone</label>
        <input
          type="tel"
          placeholder="Ex: 07012345"
          class="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500"
        />
      </div>
      <div>
        <!-- svelte-ignore a11y_label_has_associated_control -->
        <label class="block text-sm font-medium text-gray-700 mb-1">Code OTP</label>
        <input
          type="tel"
          placeholder="123456"
          class="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500"
        />
      </div>
      
      <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <div class="flex">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-yellow-500 mr-2 flex-shrink-0" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
          </svg>
        {#if selectedMethod === 'orange_money'}
          <p class="text-sm text-yellow-800">
            Veuillez entrer le code OTP reçu par SMS pour valider le paiement.
            Le code OTP est obtenu en effectuant *144*3*montant#
          </p>
        {:else}
          <p class="text-sm text-yellow-800">
            Veuillez entrer le code OTP reçu par SMS pour valider le paiement.
            Le code OTP est obtenu en effectuant *555*3*montant#
          </p>
        {/if}
        </div>
      </div>
    </div>
  {/if}
</div>