<script lang="ts">
	import { page } from '$app/stores';
	import { ApiError, api, toApiError } from '$lib/api';
	import type {
		PlayerDetail,
		ScalarBestRoundResult,
		UpdateBestWeaponResponse
	} from '$lib/types';
	import { formatDateTime, formatTime } from '$lib/format';
	import ErrorBanner from '$lib/components/ErrorBanner.svelte';
	import FragTimeline from '$lib/components/FragTimeline.svelte';
	import Icon from '$lib/components/Icon.svelte';

	let playerId = $derived(Number($page.params.id));
	let loadedId = $state(0);

	let detail = $state<PlayerDetail | null>(null);
	let loading = $state(true);
	let error = $state<ApiError | null>(null);

	let bestRound = $state<ScalarBestRoundResult | null>(null);
	let bestRoundLoading = $state(false);
	let bestRoundError = $state<string | null>(null);

	let procedureId = $state(0);
	let procedureRunning = $state(false);
	let procedureError = $state<ApiError | null>(null);
	let procedureResult = $state<UpdateBestWeaponResponse | null>(null);

	$effect(() => {
		const id = playerId;
		if (!Number.isInteger(id) || id <= 0) {
			loading = false;
			detail = null;
			error = new ApiError(400, 'Некоректний ідентифікатор гравця в адресі сторінки.');
			return;
		}
		if (loadedId === id) return;
		loadedId = id;
		void loadPage(id);
	});

	async function loadPage(id: number): Promise<void> {
		loading = true;
		error = null;
		procedureError = null;
		procedureResult = null;

		try {
			detail = await api.players.get(id);
			procedureId = detail.player.id;
		} catch (cause) {
			error = toApiError(cause);
			detail = null;
			loading = false;
			return;
		}

		loading = false;
		void loadBestRound(id);
	}

	async function refreshPlayer(): Promise<void> {
		try {
			detail = await api.players.get(playerId);
		} catch (cause) {
			error = toApiError(cause);
		}
	}

	async function loadBestRound(id: number): Promise<void> {
		bestRoundLoading = true;
		bestRoundError = null;
		try {
			bestRound = await api.functions.scalarBestRound(id);
		} catch (cause) {
			bestRound = null;
			bestRoundError = toApiError(cause).message;
		} finally {
			bestRoundLoading = false;
		}
	}

	async function runProcedure(event: SubmitEvent): Promise<void> {
		event.preventDefault();
		const id = Number(procedureId);
		if (!Number.isInteger(id) || id <= 0) {
			procedureError = new ApiError(422, 'Введіть додатне ціле значення player_id.');
			return;
		}

		procedureRunning = true;
		procedureError = null;
		procedureResult = null;

		try {
			procedureResult = await api.procedures.updateBestWeapon(id);
			if (detail && id === detail.player.id) {
				await refreshPlayer();
			}
		} catch (cause) {
			procedureError = toApiError(cause);
		} finally {
			procedureRunning = false;
		}
	}

	function roleLabel(role: 'kill' | 'death'): string {
		return role === 'kill' ? 'вбивство' : 'смерть';
	}

	function roleClass(role: 'kill' | 'death'): string {
		return role === 'kill' ? 'badge badge--kill' : 'badge badge--death';
	}
</script>

<div class="page-head">
	<div>
		<h1>{detail ? detail.player.name : 'Гравець'}</h1>
		<p>Раунди, зброя та фраги гравця</p>
	</div>
	<a class="btn btn--ghost" href="/"><Icon name="arrow-left" /> До списку гравців</a>
</div>

{#if error}
	<ErrorBanner {error} onDismiss={() => (error = null)} />
{/if}

{#if loading}
	<div class="card loading"><span class="spinner" aria-hidden="true"></span> Завантаження картки гравця…</div>
{:else if detail}
	<section class="player-card">
		<div class="player-card__avatar" aria-hidden="true">
			{detail.player.name.slice(0, 1).toUpperCase()}
		</div>
		<div class="player-card__main">
			<p class="player-card__meta">
				Ідентифікатор <span class="mono">#{detail.player.id}</span> · створено
				{formatDateTime(detail.player.created_at)}
			</p>
			<div class="player-card__facts">
				<span class="badge badge--weapon">
					Найкраща зброя: {detail.player.best_weapon ?? '—'}
				</span>
			</div>
		</div>
	</section>

	<div class="stat-grid" style="margin-top:20px">
		<div class="stat stat--green">
			<div class="stat__label">Вбивства</div>
			<div class="stat__value">{detail.totals.kills}</div>
		</div>
		<div class="stat stat--red">
			<div class="stat__label">Смерті</div>
			<div class="stat__value">{detail.totals.deaths}</div>
		</div>
		<div class="stat">
			<div class="stat__label">Раунди</div>
			<div class="stat__value">{detail.totals.rounds}</div>
		</div>
	</div>

	<FragTimeline frags={detail.frags} rounds={detail.rounds} />

	<div class="grid-2" style="margin-top:20px">
		<section class="card">
			<div class="card__head">
				<div>
					<h2 class="card__title">Найкраща зброя</h2>
					<p class="card__subtitle">Визначається за завданою шкодою</p>
				</div>
			</div>

			<ErrorBanner error={procedureError} onDismiss={() => (procedureError = null)} />

			<form onsubmit={runProcedure}>
				<div class="form-grid">
					<div class="field">
						<label for="procedure-player-id">ID гравця</label>
						<input
							id="procedure-player-id"
							type="number"
							min="1"
							step="1"
							bind:value={procedureId}
							disabled={procedureRunning}
						/>
					</div>
				</div>
				<div class="form-actions">
					<button class="btn" type="submit" disabled={procedureRunning}>
						{procedureRunning ? 'Виконання…' : 'Оновити'}
					</button>
				</div>
			</form>

			{#if procedureResult}
				<div class="success-panel" style="margin-top:16px">
					{procedureResult.player.name}: найкраща зброя — {procedureResult.best_weapon}
				</div>
			{/if}
		</section>

		<section class="card">
			<div class="card__head">
				<div>
					<h2 class="card__title">Найкращий раунд</h2>
					<p class="card__subtitle">Раунд із найбільшою кількістю вбивств</p>
				</div>
				<button
					class="btn btn--ghost btn--sm"
					type="button"
					onclick={() => loadBestRound(detail?.player.id ?? playerId)}
					disabled={bestRoundLoading}
				>
					Обчислити
				</button>
			</div>

			{#if bestRoundLoading}
				<div class="loading"><span class="spinner" aria-hidden="true"></span> Обчислення…</div>
			{:else if bestRoundError}
				<div class="notice notice--warning">{bestRoundError}</div>
			{:else if bestRound}
				<div
					class="result-box"
					class:result-box--negative={bestRound.best_round_id === -1}
				>
					<div class="result-box__value">{bestRound.best_round_id}</div>
					<div class="result-box__text">
						{#if bestRound.best_round_id === -1}
							Раундів ще немає
						{:else}
							Раунд <strong>#{bestRound.best_round_id}</strong>
						{/if}
					</div>
				</div>
			{/if}
		</section>
	</div>

	<section class="card" style="margin-top:20px">
		<div class="card__head">
			<div>
				<h2 class="card__title">
					Раунди гравця
					<span class="count-pill">{detail.rounds.length}</span>
				</h2>
				<p class="card__subtitle">Команда, рахунок і результат у кожному раунді</p>
			</div>
		</div>

		{#if detail.rounds.length === 0}
			<div class="empty-state"><strong>Раундів немає</strong>Гравець ще не брав участі в жодному раунді.</div>
		{:else}
			<div class="table-wrap">
				<table class="data-table">
					<thead>
						<tr>
							<th>Раунд</th>
							<th>Матч</th>
							<th>Карта / режим</th>
							<th>Початок</th>
							<th>Команда</th>
							<th class="num">Рахунок</th>
							<th class="num">Фрагів</th>
							<th>Результат</th>
						</tr>
					</thead>
					<tbody>
						{#each detail.rounds as round (round.id)}
							<tr>
								<td><span class="round-id">#{round.id}</span></td>
								<td class="mono">#{round.match_id}</td>
								<td>
									<div>{round.game_map ?? '—'}</div>
									{#if round.gamemode}
										<div class="text-muted" style="font-size:12px">{round.gamemode}</div>
									{/if}
								</td>
								<td class="nowrap">{formatDateTime(round.start_time)}</td>
								<td><span class="badge badge--code">{round.team}</span></td>
								<td class="num">{round.score}</td>
								<td class="num">{round.frag_count}</td>
								<td>
									{#if round.is_winner === true}
										<span class="badge badge--success">перемога</span>
									{:else if round.is_winner === false}
										<span class="badge badge--muted">поразка</span>
									{:else}
										<span class="text-muted">—</span>
									{/if}
									{#if round.winner_team}
										<span class="text-muted" style="font-size:12px"> ({round.winner_team})</span>
									{/if}
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
	</section>

	<section class="card" style="margin-top:20px">
		<div class="card__head">
			<div>
				<h2 class="card__title">
					Статистика зброї
					<span class="count-pill">{detail.weapon_stats.length}</span>
				</h2>
				<p class="card__subtitle">Влучання та завдана шкода за зброєю</p>
			</div>
		</div>

		{#if detail.weapon_stats.length === 0}
			<div class="empty-state"><strong>Даних немає</strong>Гравець ще не завдавав шкоди зброєю.</div>
		{:else}
			<div class="table-wrap">
				<table class="data-table">
					<thead>
						<tr>
							<th>Зброя</th>
							<th class="num">Влучання</th>
							<th class="num">Завдана шкода</th>
						</tr>
					</thead>
					<tbody>
						{#each detail.weapon_stats as stat (stat.weapon)}
							<tr>
								<td><span class="badge badge--weapon">{stat.weapon}</span></td>
								<td class="num">{stat.hits}</td>
								<td class="num">{stat.damage_dealt}</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
	</section>

	<section class="card" style="margin-top:20px">
		<div class="card__head">
			<div>
				<h2 class="card__title">
					Фраги гравця
					<span class="count-pill">{detail.frags.length}</span>
				</h2>
				<p class="card__subtitle">Кожен фраг один раз: роль, вбивця, жертва і зброя</p>
			</div>
		</div>

		{#if detail.frags.length === 0}
			<div class="empty-state"><strong>Фрагів немає</strong>Гравець ще не брав участі у фрагах.</div>
		{:else}
			<div class="table-wrap">
				<table class="data-table">
					<thead>
						<tr>
							<th>ID</th>
							<th>Раунд</th>
							<th>Роль</th>
							<th>Вбивця</th>
							<th>Жертва</th>
							<th>Зброя</th>
							<th>Час</th>
						</tr>
					</thead>
					<tbody>
						{#each detail.frags as frag (frag.id)}
							<tr>
								<td class="mono">{frag.id}</td>
								<td><span class="round-id">#{frag.round_id}</span></td>
								<td><span class={roleClass(frag.role)}>{roleLabel(frag.role)}</span></td>
								<td>{frag.killer_name ?? '—'}</td>
								<td>{frag.victim_name}</td>
								<td><span class="badge badge--weapon">{frag.weapon}</span></td>
								<td class="nowrap">{formatTime(frag.time)}</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
	</section>
{/if}
