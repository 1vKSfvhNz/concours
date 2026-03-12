<script>
  import PageHeader from '$lib/components/navigation/PageHeader.svelte';
</script>

<div class="min-h-screen">
  <PageHeader
    title="Mes examens"
    icon='📝'
    iconGradient='from-orange-500 to-purple-600'
    description="Entraînez-vous avec des QCM chronométrés adaptés à votre concours et à votre niveau."
  />

  <section class="container mx-auto">
    <slot />
  </section>
</div>
