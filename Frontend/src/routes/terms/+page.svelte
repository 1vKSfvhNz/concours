<script lang="ts">
  import { onMount } from 'svelte';
  
  let lastUpdated = '2024-01-01';
  
  onMount(() => {
    // Définir la date de dernière mise à jour
    lastUpdated = new Date().toISOString().split('T')[0];
  });

  function goBack() {
		window.history.back();
	}
</script>

<div class="min-h-screen bg-gradient-to-br from-blue-50 to-gray-50">
  <div class="container mx-auto px-4 py-8 max-w-4xl">
    <!-- Header -->
    <header class="mb-12 text-center">
      <h1 class="text-4xl font-bold text-gray-900 mb-4">Conditions d'utilisation</h1>
    </header>

    <!-- Content -->
    <div class="bg-white rounded-2xl shadow-lg p-8 md:p-12">
      <div class="prose prose-lg max-w-none">
        
        <!-- Introduction -->
        <section class="mb-12">
          <h2 class="text-2xl font-bold text-gray-900 mb-6">Bienvenue sur Prépa Concours BF</h2>
          <p class="text-gray-700 mb-4">
            En utilisant notre plateforme de préparation aux concours du Burkina Faso, vous acceptez les présentes conditions d'utilisation. Veuillez les lire attentivement avant de créer un compte ou d'utiliser nos services.
          </p>
        </section>

        <!-- 1. Acceptation des conditions -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">1. Acceptation des conditions</h3>
          <p class="text-gray-700 mb-4">
            En vous inscrivant sur Prépa Concours BF, vous déclarez être majeur ou avoir obtenu l'autorisation de vos parents ou tuteurs légaux. Vous acceptez de respecter toutes les conditions énoncées ci-dessous.
          </p>
        </section>

        <!-- 2. Description du service -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">2. Description du service</h3>
          <p class="text-gray-700 mb-4">
            Prépa Concours BF est une plateforme en ligne qui propose :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Des sujets d'examens des concours officiels du Burkina Faso</li>
            <li>Des tests de niveau personnalisés</li>
            <li>Un suivi de progression détaillé</li>
            <li>Des ressources pédagogiques adaptées</li>
            <li>Des simulations d'examens</li>
          </ul>
        </section>

        <!-- 3. Création de compte -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">3. Création de compte</h3>
          <p class="text-gray-700 mb-4">
            Pour utiliser nos services, vous devez créer un compte avec :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Une adresse email valide</li>
            <li>Un nom d'utilisateur unique</li>
            <li>Un code de connexion personnel à 6 chiffres</li>
          </ul>
          <p class="text-gray-700 mb-4">
            Vous êtes responsable de la confidentialité de votre code de connexion et de toutes les activités sur votre compte.
          </p>
        </section>

        <!-- 4. Code de conduite -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">4. Code de conduite</h3>
          <p class="text-gray-700 mb-4">
            En utilisant notre plateforme, vous vous engagez à :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Respecter les autres utilisateurs</li>
            <li>Ne pas partager votre compte avec d'autres personnes</li>
            <li>Ne pas tenter de contourner les mesures de sécurité</li>
            <li>Ne pas copier ou distribuer illégalement notre contenu</li>
            <li>Utiliser la plateforme uniquement à des fins éducatives</li>
          </ul>
        </section>

        <!-- 5. Propriété intellectuelle -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">5. Propriété intellectuelle</h3>
          <p class="text-gray-700 mb-4">
            Tous les contenus (textes, images, tests, sujets) présents sur Prépa Concours BF sont protégés par le droit d'auteur et appartiennent à leurs propriétaires respectifs. Vous vous engagez à :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Ne pas reproduire, distribuer ou modifier le contenu sans autorisation</li>
            <li>Utiliser le contenu uniquement pour votre préparation personnelle</li>
            <li>Ne pas utiliser le contenu à des fins commerciales</li>
          </ul>
        </section>

        <!-- 6. Limitation de responsabilité -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">6. Limitation de responsabilité</h3>
          <p class="text-gray-700 mb-4">
            Prépa Concours BF est un outil de préparation et ne garantit pas la réussite aux concours. Nous ne sommes pas responsables :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Des erreurs ou omissions dans le contenu</li>
            <li>De l'indisponibilité temporaire du service</li>
            <li>De l'utilisation que vous faites de la plateforme</li>
            <li>Des résultats obtenus aux concours</li>
          </ul>
        </section>

        <!-- 7. Modifications des conditions -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">7. Modifications des conditions</h3>
          <p class="text-gray-700 mb-4">
            Nous nous réservons le droit de modifier ces conditions d'utilisation à tout moment. Les modifications prendront effet dès leur publication sur la plateforme. Il est de votre responsabilité de consulter régulièrement cette page.
          </p>
        </section>

        <!-- 8. Résiliation -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">8. Résiliation</h3>
          <p class="text-gray-700 mb-4">
            Nous nous réservons le droit de suspendre ou de résilier votre compte en cas de violation des présentes conditions, sans préavis ni indemnité.
          </p>
        </section>

        <!-- 9. Contact -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">9. Contact</h3>
          <p class="text-gray-700 mb-4">
            Pour toute question concernant ces conditions d'utilisation, vous pouvez nous contacter à :
          </p>
          <div class="bg-gray-50 p-4 rounded-lg border border-gray-200">
            <p class="text-gray-700">
              <strong>Email :</strong> contact@prepaconcoursbf.bf<br>
              <strong>Téléphone :</strong> +226 XX XX XX XX<br>
              <strong>Adresse :</strong> Ouagadougou, Burkina Faso
            </p>
          </div>
        </section>

        <!-- Acceptance button -->
        <div class="mt-12 p-6 bg-blue-50 rounded-xl border border-blue-200">
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <h4 class="font-bold text-gray-900 mb-1">Vous acceptez ces conditions ?</h4>
              <p class="text-gray-600 text-sm">
                En créant un compte, vous acceptez pleinement ces conditions d'utilisation.
              </p>
            </div>
            <button
              on:click={goBack}
              class="bg-blue-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-blue-700 transition text-center whitespace-nowrap"
            >
              Retourner à la page précédente
            </button>
          </div>
        </div>

      </div>
    </div>

    <!-- Footer -->
    <footer class="mt-12 pt-8 border-t border-gray-200 text-center">
      <p class="text-gray-600">
        © {new Date().getFullYear()} Prépa Concours BF. Tous droits réservés.
      </p>
      <div class="mt-4">
        <a href="/privacy" class="text-blue-600 hover:underline mr-6">
          Politique de confidentialité
        </a>
        <a href="/dashboard/contact" class="text-blue-600 hover:underline">
          Contact
        </a>
      </div>
    </footer>
  </div>
</div>