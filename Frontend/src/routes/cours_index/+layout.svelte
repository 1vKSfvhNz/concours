<script>
  import PageHeader from '$lib/components/navigation/PageHeader.svelte';
</script>

<div class="min-h-screen">
  <PageHeader
    title="Mes cours"
    icon='📚'
    iconGradient='from-blue-500 to-indigo-600'
    description="Apprenez efficacement grâce à des cours structurés selon votre concours et votre niveau."
  />

  <section class="container mx-auto">
    <slot />
  </section>
</div>
