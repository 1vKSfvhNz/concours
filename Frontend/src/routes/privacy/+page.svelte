<script lang="ts">
  import { onMount } from 'svelte';
  
  let lastUpdated = '2024-01-01';
  
  onMount(() => {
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
      <h1 class="text-4xl font-bold text-gray-900 mb-4">Politique de confidentialité</h1>
    </header>

    <!-- Content -->
    <div class="bg-white rounded-2xl shadow-lg p-8 md:p-12">
      <div class="prose prose-lg max-w-none">
        
        <!-- Introduction -->
        <section class="mb-12">
          <h2 class="text-2xl font-bold text-gray-900 mb-6">Protection de vos données personnelles</h2>
          <p class="text-gray-700 mb-4">
            Chez Prépa Concours BF, nous accordons une grande importance à la protection de vos données personnelles. Cette politique explique comment nous collectons, utilisons et protégeons vos informations.
          </p>
          <p class="text-gray-700 mb-4">
            En utilisant notre plateforme, vous acceptez les pratiques décrites dans cette politique de confidentialité.
          </p>
        </section>

        <!-- 1. Informations collectées -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">1. Informations que nous collectons</h3>
          <p class="text-gray-700 mb-4">
            Nous collectons les informations suivantes lorsque vous utilisez notre service :
          </p>
          
          <h4 class="font-bold text-gray-900 mt-6 mb-3">Informations d'inscription :</h4>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Adresse email</li>
            <li>Nom d'utilisateur</li>
            <li>Nom complet (optionnel)</li>
            <li>Code de connexion (chiffré)</li>
          </ul>

          <h4 class="font-bold text-gray-900 mt-6 mb-3">Données d'utilisation :</h4>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Résultats des tests et exercices</li>
            <li>Temps passé sur les différentes sections</li>
            <li>Progression dans les cours</li>
            <li>Date et heure de connexion</li>
          </ul>

          <h4 class="font-bold text-gray-900 mt-6 mb-3">Données techniques :</h4>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Adresse IP</li>
            <li>Type de navigateur et version</li>
            <li>Système d'exploitation</li>
            <li>Appareil utilisé</li>
          </ul>
        </section>

        <!-- 2. Utilisation des informations -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">2. Comment nous utilisons vos informations</h3>
          <p class="text-gray-700 mb-4">
            Nous utilisons vos données pour :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Créer et gérer votre compte</li>
            <li>Personnaliser votre expérience d'apprentissage</li>
            <li>Suivre votre progression et vous proposer des exercices adaptés</li>
            <li>Vous envoyer des notifications importantes (codes de connexion, mises à jour)</li>
            <li>Améliorer nos services et développer de nouvelles fonctionnalités</li>
            <li>Assurer la sécurité de votre compte</li>
          </ul>
        </section>

        <!-- 3. Protection des données -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">3. Protection de vos données</h3>
          <p class="text-gray-700 mb-4">
            Nous mettons en œuvre des mesures de sécurité techniques et organisationnelles pour protéger vos données contre tout accès non autorisé, modification, divulgation ou destruction.
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Votre code de connexion est chiffré de manière irréversible</li>
            <li>Les communications avec notre serveur sont sécurisées (HTTPS)</li>
            <li>Accès restreint aux données sensibles</li>
            <li>Surveillance régulière de nos systèmes</li>
            <li>Sauvegardes régulières et sécurisées</li>
          </ul>
        </section>

        <!-- 4. Conservation des données -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">4. Conservation des données</h3>
          <p class="text-gray-700 mb-4">
            Nous conservons vos données personnelles aussi longtemps que nécessaire pour fournir nos services, ou aussi longtemps que requis par la loi.
          </p>
          <div class="bg-gray-50 p-4 rounded-lg border border-gray-200 mt-4">
            <p class="text-gray-700">
              <strong>Données de compte :</strong> Conservées jusqu'à la suppression de votre compte<br>
              <strong>Données d'activité :</strong> Conservées pour améliorer nos services<br>
              <strong>Données de connexion :</strong> Conservées pendant 6 mois à des fins de sécurité
            </p>
          </div>
        </section>

        <!-- 5. Partage des informations -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">5. Partage de vos informations</h3>
          <p class="text-gray-700 mb-4">
            Nous ne vendons, n'échangeons ni ne louons vos informations personnelles à des tiers. Nous pouvons partager vos données dans les cas suivants :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Avec votre consentement explicite</li>
            <li>Pour répondre à une obligation légale (mandat, ordre judiciaire)</li>
            <li>Pour protéger nos droits, votre sécurité ou celle d'autrui</li>
            <li>Avec des prestataires de services qui nous aident à fournir notre service (hébergement, email)</li>
          </ul>
        </section>

        <!-- 6. Vos droits -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">6. Vos droits</h3>
          <p class="text-gray-700 mb-4">
            Conformément à la législation sur la protection des données, vous disposez des droits suivants :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li><strong>Droit d'accès :</strong> Accéder à vos données personnelles</li>
            <li><strong>Droit de rectification :</strong> Corriger des données inexactes</li>
            <li><strong>Droit à l'effacement :</strong> Supprimer vos données</li>
            <li><strong>Droit à la limitation :</strong> Limiter le traitement de vos données</li>
            <li><strong>Droit à la portabilité :</strong> Recevoir vos données dans un format structuré</li>
            <li><strong>Droit d'opposition :</strong> Vous opposer au traitement de vos données</li>
          </ul>
          <p class="text-gray-700 mb-4">
            Pour exercer ces droits, contactez-nous à l'adresse email indiquée ci-dessous.
          </p>
        </section>

        <!-- 7. Cookies -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">7. Cookies et technologies similaires</h3>
          <p class="text-gray-700 mb-4">
            Nous utilisons des cookies et des technologies similaires pour :
          </p>
          <ul class="list-disc pl-6 text-gray-700 mb-4 space-y-2">
            <li>Mémoriser votre session de connexion</li>
            <li>Personnaliser votre expérience</li>
            <li>Analyser l'utilisation de notre plateforme</li>
            <li>Améliorer nos services</li>
          </ul>
          <p class="text-gray-700 mb-4">
            Vous pouvez contrôler l'utilisation des cookies via les paramètres de votre navigateur.
          </p>
        </section>

        <!-- 8. Modifications de la politique -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">8. Modifications de cette politique</h3>
          <p class="text-gray-700 mb-4">
            Nous pouvons mettre à jour cette politique de confidentialité périodiquement. Les modifications seront publiées sur cette page avec la date de mise à jour. Nous vous encourageons à consulter régulièrement cette politique.
          </p>
        </section>

        <!-- 9. Contact -->
        <section class="mb-10">
          <h3 class="text-xl font-bold text-gray-900 mb-4">9. Contact et délégué à la protection des données</h3>
          <p class="text-gray-700 mb-4">
            Pour toute question concernant cette politique de confidentialité ou pour exercer vos droits, vous pouvez contacter notre délégué à la protection des données :
          </p>
          <div class="bg-gray-50 p-4 rounded-lg border border-gray-200">
            <p class="text-gray-700">
              <strong>Email :</strong> dpo@prepaconcoursbf.bf<br>
              <strong>Adresse postale :</strong><br>
              Délégué à la Protection des Données<br>
              Prépa Concours BF<br>
              BP 0000<br>
              Ouagadougou, Burkina Faso
            </p>
          </div>
          <p class="text-gray-700 mt-4">
            Vous avez également le droit d'introduire une réclamation auprès de l'autorité de protection des données compétente.
          </p>
        </section>

        <!-- Acceptance box -->
        <div class="mt-12 p-6 bg-blue-50 rounded-xl border border-blue-200">
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <h4 class="font-bold text-gray-900 mb-1">Vous acceptez notre politique de confidentialité ?</h4>
              <p class="text-gray-600 text-sm">
                En créant un compte, vous acceptez le traitement de vos données conformément à cette politique.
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
        <a href="/terms" class="text-blue-600 hover:underline mr-6">
          Conditions d'utilisation
        </a>
        <a href="/dashboard/contact" class="text-blue-600 hover:underline">
          Contact
        </a>
      </div>
    </footer>
  </div>
</div>