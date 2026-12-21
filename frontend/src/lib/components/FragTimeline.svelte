<script lang="ts">
	/**
	 * Єдиний насичений елемент інтерфейсу: стрічка фрагів гравця за раундами.
	 * Будується з даних картки гравця, без додаткових запитів.
	 * Кожен раунд має рівний сегмент осі; всередині нього фраг стоїть на
	 * своєму часі від початку до кінця раунду. Бурштин = вбивство, сірий = смерть.
	 */
	import { formatTime } from '$lib/format';
	import type { PlayerFrag, PlayerRound } from '$lib/types';

	let { frags, rounds }: { frags: PlayerFrag[]; rounds: PlayerRound[] } = $props();

	const orderedRounds = $derived([...rounds].sort((a, b) => a.id - b.id));
	const segment = $derived(orderedRounds.length > 0 ? 100 / orderedRounds.length : 100);

	interface Tick {
		id: number;
		left: number;
		kill: boolean;
		title: string;
	}

	const ticks = $derived.by<Tick[]>(() => {
		const position = new Map(orderedRounds.map((round, index) => [round.id, index]));
		return frags.map((frag) => {
			const index = position.get(frag.round_id) ?? 0;
			const round = orderedRounds[index];
			const start = round ? Date.parse(round.start_time.replace(' ', 'T')) : 0;
			const end = round?.end_time
				? Date.parse(round.end_time.replace(' ', 'T'))
				: start + 1000;
			const time = Date.parse(frag.time.replace(' ', 'T'));
			const ratio =
				end > start ? Math.min(Math.max((time - start) / (end - start), 0), 1) : 0.5;
			return {
				id: frag.id,
				left: index * segment + ratio * segment,
				kill: frag.role === 'kill',
				title: `#${frag.id} · раунд #${frag.round_id} · ${formatTime(frag.time)} · ${
					frag.role === 'kill' ? 'вбивство' : 'смерть'
				} · ${frag.weapon} · ${frag.killer_name ?? 'оточення'} → ${frag.victim_name}`
			};
		});
	});
</script>

{#if frags.length > 0 && orderedRounds.length > 0}
	<section class="timeline" aria-label="Стрічка фрагів за раундами">
		<div class="timeline__head">
			<h2 class="timeline__title">Стрічка фрагів за раундами</h2>
			<span class="timeline__meta">{frags.length} фрагів · {orderedRounds.length} раундів</span>
		</div>

		<div class="timeline__track">
			<div class="timeline__grid">
				{#each orderedRounds as round, index (round.id)}
					<span class="timeline__boundary" style:left={`${index * segment}%`}></span>
				{/each}
			</div>
			{#each ticks as tick (tick.id)}
				<span
					class="timeline__tick"
					class:timeline__tick--kill={tick.kill}
					style:left={`${tick.left}%`}
					title={tick.title}
				></span>
			{/each}
		</div>

		<div class="timeline__axis">
			{#each orderedRounds as round, index (round.id)}
				<span class="round-id timeline__segment-label" style:left={`${index * segment}%`}>
					#{round.id}
				</span>
			{/each}
		</div>

		<div class="timeline__legend">
			<span><i class="timeline__kill"></i> вбивство</span>
			<span><i></i> смерть</span>
			<span>тік — час фрагу в раунді</span>
		</div>
	</section>
{/if}
