<script lang="ts">
	import type { Snippet } from 'svelte';
	import { page } from '$app/stores';
	import Icon from '$lib/components/Icon.svelte';
	// Локальні шрифти: латиниця + кирилиця, без зовнішніх CDN.
	import '@fontsource/ibm-plex-sans/latin-400.css';
	import '@fontsource/ibm-plex-sans/latin-500.css';
	import '@fontsource/ibm-plex-sans/cyrillic-400.css';
	import '@fontsource/ibm-plex-sans/cyrillic-500.css';
	import '@fontsource/ibm-plex-mono/latin-400.css';
	import '@fontsource/ibm-plex-mono/cyrillic-400.css';
	import '../app.css';

	let { children }: { children: Snippet } = $props();

	const links = [
		{ href: '/', label: 'Гравці', icon: 'users' as const },
		{ href: '/frags', label: 'Фраги', icon: 'target' as const },
		{ href: '/functions', label: 'Функції БД', icon: 'database' as const }
	];

	function isActive(href: string): boolean {
		const path = $page.url.pathname;
		if (href === '/') {
			return path === '/' || path.startsWith('/players');
		}
		return path.startsWith(href);
	}
</script>

<header class="site-header">
	<div class="site-header__inner">
		<a class="brand" href="/">
			<span class="brand__mark" aria-hidden="true"><Icon name="crosshair" /></span>
			<span class="brand__text">
				<span class="brand__title">playerstats</span>
				<span class="brand__subtitle">Статистика матчів</span>
			</span>
		</a>

		<nav class="main-nav" aria-label="Головна навігація">
			{#each links as link (link.href)}
				<a
					href={link.href}
					class:active={isActive(link.href)}
					aria-current={isActive(link.href) ? 'page' : undefined}
				>
					<Icon name={link.icon} />
					{link.label}
				</a>
			{/each}
		</nav>
	</div>
</header>

<main class="page">
	{@render children()}
</main>
