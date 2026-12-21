<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError, api, toApiError } from '$lib/api';
	import type {
		Player,
		Round,
		ScalarBestRoundResult,
		TableFunctionName,
		TableFunctionResult,
		TableRow
	} from '$lib/types';
	import { formatCell, formatDateTime } from '$lib/format';
	import ErrorBanner from '$lib/components/ErrorBanner.svelte';

	interface FunctionOption {
		value: TableFunctionName;
		title: string;
		description: string;
	}

	const functionOptions: FunctionOption[] = [
		{
			value: 'players-of-round',
			title: 'Гравці раунду',
			description: 'Усі гравці, які брали участь у вибраному раунді'
		},
		{
			value: 'player-frag-count',
			title: 'Гравці та їхні фраги',
			description: 'Кількість фрагів кожного гравця раунду'
		},
		{
			value: 'participant-frag-count',
			title: 'Фраги учасників',
			description: 'Кількість фрагів кожного учасника раунду'
		},
		{
			value: 'every-second-participant-frags',
			title: 'Фраги кожного другого учасника',
			description: 'Фраги половини учасників раунду'
		}
	];

	const columnLabels: Record<string, string> = {
		id: 'ID',
		name: "Ім'я",
		best_weapon: 'Найкраща зброя',
		created_at: 'Створено',
		participant_id: 'Учасник',
		frag_count: 'Фрагів',
		round_id: 'Раунд',
		killer_id: 'Вбивця',
		victim_id: 'Жертва',
		weapon: 'Зброя',
		time: 'Час'
	};

	let players = $state<Player[]>([]);
	let rounds = $state<Round[]>([]);
	let loading = $state(true);
	let loadError = $state<ApiError | null>(null);

	let selectedPlayer = $state(0);
	let scalarResult = $state<ScalarBestRoundResult | null>(null);
	let scalarError = $state<ApiError | null>(null);
	let scalarLoading = $state(false);

	let selectedFunction = $state<TableFunctionName>('players-of-round');
	let selectedRound = $state(0);
	let tableResult = $state<TableFunctionResult | null>(null);
	let tableError = $state<ApiError | null>(null);
	let tableLoading = $state(false);

	const currentFunction = $derived(
		functionOptions.find((option) => option.value === selectedFunction) ?? functionOptions[0]
	);

	const tableColumns = $derived.by(() => {
		if (!tableResult) return [] as string[];
		if (tableResult.columns.length > 0) return tableResult.columns;
		const first = tableResult.rows[0];
		return first && !Array.isArray(first) ? Object.keys(first) : [];
	});

	onMount(() => {
		void initialLoad();
	});

	async function initialLoad(): Promise<void> {
		loading = true;
		loadError = null;
		try {
			const [playersResponse, roundsResponse] = await Promise.all([
				api.players.list({ limit: 100 }),
				api.rounds.list()
			]);
			players = playersResponse.items;
			rounds = roundsResponse.items;

			if (players.length > 0) {
				selectedPlayer = players[0].id;
			}
			if (rounds.length > 0) {
				selectedRound = rounds[0].id;
			}

			if (selectedPlayer > 0) void runScalar();
			if (selectedRound > 0) void runTable();
		} catch (cause) {
			loadError = toApiError(cause);
		} finally {
			loading = false;
		}
	}

	async function runScalar(): Promise<void> {
		if (selectedPlayer <= 0) {
			scalarError = new ApiError(422, 'Оберіть гравця зі списку');
			return;
		}
		scalarLoading = true;
		scalarError = null;
		scalarResult = null;
		try {
			scalarResult = await api.functions.scalarBestRound(selectedPlayer);
		} catch (cause) {
			scalarError = toApiError(cause);
		} finally {
			scalarLoading = false;
		}
	}

	async function runTable(): Promise<void> {
		if (selectedRound <= 0) {
			tableError = new ApiError(422, 'Оберіть раунд зі списку');
			return;
		}
		tableLoading = true;
		tableError = null;
		tableResult = null;
		try {
			tableResult = await api.functions.table(selectedFunction, selectedRound);
		} catch (cause) {
			tableError = toApiError(cause);
		} finally {
			tableLoading = false;
		}
	}

	function onPlayerChange(event: Event): void {
		selectedPlayer = Number((event.currentTarget as HTMLSelectElement).value);
		void runScalar();
	}

	function onFunctionChange(event: Event): void {
		selectedFunction = (event.currentTarget as HTMLSelectElement).value as TableFunctionName;
		tableResult = null;
		void runTable();
	}

	function onRoundChange(event: Event): void {
		selectedRound = Number((event.currentTarget as HTMLSelectElement).value);
		void runTable();
	}

	function tableCell(row: TableRow, column: string, columnIndex: number): string {
		if (Array.isArray(row)) return formatCell(row[columnIndex]);
		return formatCell(row[column]);
	}

	function columnLabel(column: string): string {
		return columnLabels[column] ?? column;
	}
</script>

<div class="page-head">
	<div>
		<h1>Функції БД</h1>
		<p>Обчислення на сервері для гравців і раундів</p>
	</div>
</div>

{#if loadError}
	<ErrorBanner error={loadError} onDismiss={() => (loadError = null)} />
{/if}

{#if loading}
	<div class="card loading"><span class="spinner" aria-hidden="true"></span> Завантаження…</div>
{:else}
	<section class="card">
		<div class="card__head">
			<div>
				<h2 class="card__title">Найкращий раунд гравця</h2>
				<p class="card__subtitle">Раунд із найбільшою кількістю вбивств</p>
			</div>
		</div>

		<ErrorBanner error={scalarError} onDismiss={() => (scalarError = null)} />

		<div class="toolbar">
			<div class="field">
				<label for="scalar-player">Гравець</label>
				<select id="scalar-player" value={selectedPlayer} onchange={onPlayerChange}>
					{#if players.length === 0}
						<option value={0}>— немає гравців —</option>
					{/if}
					{#each players as player (player.id)}
						<option value={player.id}>#{player.id} — {player.name}</option>
					{/each}
				</select>
			</div>
			<button class="btn" type="button" onclick={runScalar} disabled={scalarLoading}>
				{scalarLoading ? 'Обчислення…' : 'Обчислити'}
			</button>
		</div>

		{#if scalarLoading}
			<div class="loading"><span class="spinner" aria-hidden="true"></span> Обчислення…</div>
		{:else if scalarResult}
			<div class="result-box" class:result-box--negative={scalarResult.best_round_id === -1}>
				<div class="result-box__value">{scalarResult.best_round_id}</div>
				<div class="result-box__text">
					{#if scalarResult.best_round_id === -1}
						Раундів ще немає
					{:else}
						Раунд <strong>#{scalarResult.best_round_id}</strong>
					{/if}
				</div>
			</div>
		{/if}
	</section>

	<section class="card" style="margin-top:20px">
		<div class="card__head">
			<div>
				<h2 class="card__title">Функції за раундом</h2>
				<p class="card__subtitle">Оберіть функцію та раунд</p>
			</div>
		</div>

		<ErrorBanner error={tableError} onDismiss={() => (tableError = null)} />

		<div class="toolbar">
			<div class="field field--grow">
				<label for="table-function">Функція</label>
				<select id="table-function" value={selectedFunction} onchange={onFunctionChange}>
					{#each functionOptions as option (option.value)}
						<option value={option.value}>{option.title}</option>
					{/each}
				</select>
			</div>
			<div class="field">
				<label for="table-round">Раунд</label>
				<select id="table-round" value={selectedRound} onchange={onRoundChange}>
					{#if rounds.length === 0}
						<option value={0}>— немає раундів —</option>
					{/if}
					{#each rounds as round (round.id)}
						<option value={round.id}>
							#{round.id} · {round.game_map} · {formatDateTime(round.start_time)}
						</option>
					{/each}
				</select>
			</div>
			<button class="btn" type="button" onclick={runTable} disabled={tableLoading}>
				{tableLoading ? 'Виконання…' : 'Виконати'}
			</button>
		</div>

		<p class="toolbar__note">{currentFunction.description}</p>

		{#if tableLoading}
			<div class="loading"><span class="spinner" aria-hidden="true"></span> Обчислення…</div>
		{:else if tableResult}
			{#if tableResult.rows.length === 0}
				<div class="empty-state">
					<strong>Порожній результат</strong>
					Для цього раунду рядків немає
				</div>
			{:else}
				<div class="table-wrap">
					<table class="data-table">
						<thead>
							<tr>
								{#each tableColumns as column (column)}
									<th>{columnLabel(column)}</th>
								{/each}
							</tr>
						</thead>
						<tbody>
							{#each tableResult.rows as row, index (index)}
								<tr>
									{#each tableColumns as column, columnIndex (column)}
										<td>{tableCell(row, column, columnIndex)}</td>
									{/each}
								</tr>
							{/each}
						</tbody>
					</table>
				</div>
			{/if}
		{/if}
	</section>
{/if}
