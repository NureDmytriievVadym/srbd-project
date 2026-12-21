<script lang="ts">
	/**
	 * Один набір лінійних іконок (lucide), 16px, stroke 1.5, колір текстової ролі.
	 * Іконки декоративні: підпис поруч завжди є в розмітці.
	 */
	type IconName =
		| 'crosshair'
		| 'users'
		| 'target'
		| 'database'
		| 'plus'
		| 'search'
		| 'x'
		| 'alert'
		| 'arrow-left'
		| 'refresh'
		| 'check';

	let {
		name,
		size = 16,
		class: className = ''
	}: { name: IconName; size?: number; class?: string } = $props();
</script>

<svg
	class={className}
	width={size}
	height={size}
	viewBox="0 0 24 24"
	fill="none"
	stroke="currentColor"
	stroke-width="1.5"
	stroke-linecap="round"
	stroke-linejoin="round"
	aria-hidden="true"
	focusable="false"
>
	{#if name === 'crosshair'}
		<circle cx="12" cy="12" r="10" /><line x1="22" x2="18" y1="12" y2="12" /><line
			x1="6"
			x2="2"
			y1="12"
			y2="12"
		/><line x1="12" x2="12" y1="6" y2="2" /><line x1="12" x2="12" y1="22" y2="18" />
	{:else if name === 'users'}
		<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path
			d="M22 21v-2a4 4 0 0 0-3-3.87"
		/><path d="M16 3.13a4 4 0 0 1 0 7.75" />
	{:else if name === 'target'}
		<circle cx="12" cy="12" r="10" /><circle cx="12" cy="12" r="6" /><circle
			cx="12"
			cy="12"
			r="2"
		/>
	{:else if name === 'database'}
		<ellipse cx="12" cy="5" rx="9" ry="3" /><path d="M3 5v14a9 3 0 0 0 18 0V5" /><path
			d="M3 12a9 3 0 0 0 18 0"
		/>
	{:else if name === 'plus'}
		<path d="M5 12h14" /><path d="M12 5v14" />
	{:else if name === 'search'}
		<circle cx="11" cy="11" r="8" /><path d="m21 21-4.3-4.3" />
	{:else if name === 'x'}
		<path d="M18 6 6 18" /><path d="m6 6 12 12" />
	{:else if name === 'alert'}
		<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3" /><path
			d="M12 9v4"
		/><path d="M12 17h.01" />
	{:else if name === 'arrow-left'}
		<path d="m12 19-7-7 7-7" /><path d="M19 12H5" />
	{:else if name === 'refresh'}
		<path d="M21 12a9 9 0 1 1-3-6.7L21 8" /><path d="M21 3v5h-5" />
	{:else if name === 'check'}
		<path d="M20 6 9 17l-5-5" />
	{/if}
</svg>
