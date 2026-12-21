<script lang="ts">
	import type { ApiError } from '$lib/api';
	import Icon from '$lib/components/Icon.svelte';

	let {
		error = null,
		onDismiss
	}: {
		error?: ApiError | null;
		onDismiss?: () => void;
	} = $props();

	const hint = $derived.by(() => {
		const code = error?.error?.code;
		if (code === 50069) return 'Гравця з таким ID не знайдено';
		if (code === 80085) return 'У гравця немає зіграних раундів';
		return null;
	});
</script>

{#if error}
	<aside class="error-banner" role="alert">
		<div class="error-banner__icon" aria-hidden="true"><Icon name="alert" /></div>

		<div class="error-banner__body">
			<h3>Не вдалося виконати дію</h3>
			<p>{error.message}</p>
			{#if hint}
				<p class="error-banner__hint">{hint}</p>
			{/if}
		</div>

		{#if onDismiss}
			<button class="error-banner__close" type="button" onclick={onDismiss} aria-label="Закрити">
				<Icon name="x" />
			</button>
		{/if}
	</aside>
{/if}
