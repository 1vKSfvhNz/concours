<script lang="ts">
	import { createEventDispatcher } from 'svelte';
	
	export let isLoading = false;
	
	const dispatch = createEventDispatcher();
	
	let username = '';
	let password = '';
	
	function handleSubmit(e: Event) {
		e.preventDefault();
		dispatch('submit', { username, password });
	}
</script>

<form class="mt-8 space-y-6" on:submit={handleSubmit}>
	<div class="rounded-md shadow-sm -space-y-px">
		<div>
			<label for="username" class="sr-only">Nom d'utilisateur ou email</label>
			<input
				id="username"
				name="username"
				type="text"
				required
				class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-t-md focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm"
				placeholder="Nom d'utilisateur ou email"
				bind:value={username}
				disabled={isLoading}
			/>
		</div>
		<div>
			<label for="password" class="sr-only">Mot de passe</label>
			<input
				id="password"
				name="password"
				type="password"
				required
				class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-b-md focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm"
				placeholder="Mot de passe"
				bind:value={password}
				disabled={isLoading}
			/>
		</div>
	</div>

	<div>
		<button
			type="submit"
			class="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
			disabled={isLoading}
		>
			{#if isLoading}
				<svg class="animate-spin h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
					<circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
					<path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
				</svg>
			{:else}
				Se connecter
			{/if}
		</button>
	</div>
</form>