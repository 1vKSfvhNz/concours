<script>
  import PageHeader from '$lib/components/navigation/PageHeader.svelte';
</script>

<div class="min-h-screen">
  <PageHeader
    title="Abonnement & Paiement"
    icon='💳'
    iconGradient='from-green-500 to-emerald-500'
    description="Choisissez un plan pour accéder aux cours et examens premium."
  />

  <section class="container mx-auto">
    <slot />
  </section>
</div>
