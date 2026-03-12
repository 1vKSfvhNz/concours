<script>
  import PageHeader from '$lib/components/navigation/PageHeader.svelte';
</script>

<div class="min-h-screen">
  <PageHeader
    title="Ma progression"
    icon='📊'
    iconGradient='from-blue-500 to-cyan-500'
    description="Suivez votre évolution, analysez vos performances et atteignez vos objectifs."
  />

  <section class="container mx-auto">
    <slot />
  </section>
</div>

