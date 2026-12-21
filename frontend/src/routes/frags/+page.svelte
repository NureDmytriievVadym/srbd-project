<script lang="ts">
	import { onMount } from 'svelte';
	import { api, toApiError, type ApiError } from '$lib/api';
	import type { Frag, FragPayload, Participant, Player, Round } from '$lib/types';
	import { formatDateTime, toApiDateTime, toLocalInput } from '$lib/format';
	import ErrorBanner from '$lib/components/ErrorBanner.svelte';

	let frags = $state<Frag[]>([]);
	let rounds = $state<Round[]>([]);
	let participants = $state<Participant[]>([]);
	let players = $state<Player[]>([]);

	let loading = $state(true);
	let error = $state<ApiError | null>(null);
	let validationMessage = $state<string | null>(null);
	let saving = $state(false);
	let deletingId = $state<number | null>(null);
	let editingId = $state<number | null>(null);
	let formPanel = $state<HTMLDivElement | null>(null);

	let form = $state<{
		round_id: number;
		killer_id: number;
		victim_id: number;
		weapon: string;
		time: string;
	}>({
		round_id: 0,
		killer_id: 0,
		victim_id: 0,
		weapon: '',
		time: ''
	});

	const roundParticipants = $derived(
		participants.filter((participant) => participant.round_id === form.round_id)
	);

	onMount(() => {
		void loadAll();
	});

	async function loadAll(): Promise<void> {
		loading = true;
		error = null;
		try {
			const [fragsResponse, roundsResponse, playersResponse] = await Promise.all([
				api.frags.list(),
				api.rounds.list(),
				api.players.list({ limit: 100 })
			]);

			frags = fragsResponse.items;
			rounds = roundsResponse.items;
			players = playersResponse.items;

			// Запитуємо учасників окремо для кожного раунду: контракт гарантує
			// фільтр ?round_id=, а дублювання на всяк випадок прибираємо за id.
			const participantResponses = await Promise.all(
				rounds.map((round) => api.participants.list(round.id))
			);
			const participantsById = new Map<number, Participant>();
			for (const response of participantResponses) {
				for (const participant of response.items) {
					participantsById.set(participant.id, participant);
				}
			}
			participants = [...participantsById.values()];

			if (form.round_id === 0 && rounds.length > 0) {
				form.round_id = rounds[0].id;
			}
		} catch (cause) {
			error = toApiError(cause);
		} finally {
			loading = false;
		}
	}

	async function loadFrags(): Promise<void> {
		try {
			const response = await api.frags.list();
			frags = response.items;
		} catch (cause) {
			error = toApiError(cause);
		}
	}

	function playerName(playerId: number | null): string {
		if (playerId === null) return 'без гравця';
		const player = players.find((item) => item.id === playerId);
		return player ? player.name : `player #${playerId}`;
	}

	function participantLabel(participant: Participant): string {
		return `#${participant.id} — ${playerName(participant.player_id)} · ${participant.team}`;
	}

	function participantsOfRound(roundId: number): Participant[] {
		return participants.filter((participant) => participant.round_id === roundId);
	}

	function onFormRoundChange(event: Event): void {
		const roundId = Number((event.currentTarget as HTMLSelectElement).value);
		form.round_id = roundId;
		const available = participantsOfRound(roundId);
		if (!available.some((participant) => participant.id === form.killer_id)) {
			form.killer_id = 0;
		}
		if (!available.some((participant) => participant.id === form.victim_id)) {
			form.victim_id = 0;
		}
	}

	function resetForm(): void {
		const roundId = form.round_id || rounds[0]?.id || 0;
		form = {
			round_id: roundId,
			killer_id: 0,
			victim_id: 0,
			weapon: '',
			time: ''
		};
		editingId = null;
		validationMessage = null;
	}

	function startEdit(frag: Frag): void {
		editingId = frag.id;
		form = {
			round_id: frag.round_id,
			killer_id: frag.killer_id ?? 0,
			victim_id: frag.victim_id,
			weapon: frag.weapon,
			time: toLocalInput(frag.time)
		};
		validationMessage = null;
		error = null;
		formPanel?.scrollIntoView({ behavior: 'smooth', block: 'start' });
	}

	function cancelEdit(): void {
		resetForm();
	}

	async function submitFrag(event: SubmitEvent): Promise<void> {
		event.preventDefault();
		validationMessage = null;

		if (form.round_id <= 0) {
			validationMessage = 'Оберіть раунд.';
			return;
		}
		if (form.victim_id <= 0) {
			validationMessage = 'Оберіть жертву фрагу.';
			return;
		}
		if (form.killer_id > 0 && form.killer_id === form.victim_id) {
			validationMessage = 'Вбивця та жертва не можуть бути одним і тим самим учасником.';
			return;
		}
		if (!form.weapon.trim()) {
			validationMessage = 'Вкажіть зброю (наприклад, AK-47).';
			return;
		}

		const payload: FragPayload = {
			round_id: form.round_id,
			killer_id: form.killer_id > 0 ? form.killer_id : null,
			victim_id: form.victim_id,
			weapon: form.weapon.trim(),
			time: toApiDateTime(form.time)
		};

		saving = true;
		error = null;
		try {
			if (editingId !== null) {
				await api.frags.update(editingId, payload);
			} else {
				await api.frags.create(payload);
			}
			resetForm();
			await loadFrags();
		} catch (cause) {
			error = toApiError(cause);
		} finally {
			saving = false;
		}
	}

	async function removeFrag(frag: Frag): Promise<void> {
		const confirmed = window.confirm(
			`Видалити фраг #${frag.id} (${frag.killer_name ?? 'без вбивці'} → ${frag.victim_name}, ${frag.weapon})?`
		);
		if (!confirmed) return;

		deletingId = frag.id;
		error = null;
		try {
			await api.frags.remove(frag.id);
			if (editingId === frag.id) {
				resetForm();
			}
			await loadFrags();
		} catch (cause) {
			error = toApiError(cause);
		} finally {
			deletingId = null;
		}
	}
</script>

<div class="page-head">
	<div>
		<h1>Фраги</h1>
		<p>Додавання, редагування та видалення фрагів</p>
	</div>
	<span class="count-pill">{frags.length} фрагів</span>
</div>

<ErrorBanner {error} onDismiss={() => (error = null)} />

<div class="card" bind:this={formPanel} style="margin-bottom:20px">
	<div class="card__head">
		<div>
			<h2 class="card__title">
				{editingId !== null ? `Редагування фрагу #${editingId}` : 'Новий фраг'}
			</h2>
		</div>
		{#if editingId !== null}
			<button class="btn btn--ghost btn--sm" type="button" onclick={cancelEdit} disabled={saving}>
				Скасувати редагування
			</button>
		{/if}
	</div>

	{#if validationMessage}
		<div class="notice notice--warning" style="margin-bottom:16px">{validationMessage}</div>
	{/if}

	<form onsubmit={submitFrag}>
		<div class="form-grid form-grid--3">
			<div class="field">
				<label for="frag-round">Раунд *</label>
				<select id="frag-round" value={form.round_id} onchange={onFormRoundChange} disabled={saving}>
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

			<div class="field">
				<label for="frag-killer">Вбивця</label>
				<select id="frag-killer" bind:value={form.killer_id} disabled={saving}>
					<option value={0}>— без вбивці —</option>
					{#each roundParticipants as participant (participant.id)}
						<option value={participant.id}>{participantLabel(participant)}</option>
					{/each}
				</select>
			</div>

			<div class="field">
				<label for="frag-victim">Жертва *</label>
				<select id="frag-victim" bind:value={form.victim_id} disabled={saving}>
					<option value={0}>— оберіть жертву —</option>
					{#each roundParticipants as participant (participant.id)}
						<option value={participant.id}>{participantLabel(participant)}</option>
					{/each}
				</select>
			</div>

			<div class="field">
				<label for="frag-weapon">Зброя *</label>
				<input
					id="frag-weapon"
					type="text"
					maxlength="32"
					placeholder="AK-47"
					list="weapon-suggestions"
					bind:value={form.weapon}
					disabled={saving}
				/>
				<datalist id="weapon-suggestions">
					<option value="AK-47"></option>
					<option value="M4A1-S"></option>
					<option value="AWP"></option>
					<option value="Glock-18"></option>
					<option value="FAMAS"></option>
					<option value="Galil AR"></option>
					<option value="fall"></option>
					<option value="world"></option>
				</datalist>
			</div>

			<div class="field">
				<label for="frag-time">Час фрагу</label>
				<input
					id="frag-time"
					type="datetime-local"
					bind:value={form.time}
					disabled={saving}
				/>
				<span class="hint">Порожнє — поточний час</span>
			</div>

			{#if roundParticipants.length === 0}
				<div class="field">
					<span class="hint" style="margin-top:24px">
						У цьому раунді немає учасників
					</span>
				</div>
			{/if}
		</div>

		<div class="form-actions">
			<button
				class="btn"
				type="submit"
				disabled={saving || form.round_id <= 0 || roundParticipants.length === 0}
			>
				{saving
					? 'Збереження…'
					: editingId !== null
						? 'Зберегти зміни'
						: 'Створити фраг'}
			</button>
			{#if editingId !== null}
				<button class="btn btn--ghost" type="button" onclick={cancelEdit} disabled={saving}>
					Скасувати
				</button>
			{:else}
				<button class="btn btn--ghost" type="button" onclick={resetForm} disabled={saving}>
					Очистити
				</button>
			{/if}
		</div>
	</form>
</div>

<section class="card">
	<div class="card__head">
		<div>
			<h2 class="card__title">
				Усі фраги
				<span class="count-pill">{frags.length}</span>
			</h2>
		</div>
	</div>

	{#if loading}
		<div class="loading"><span class="spinner" aria-hidden="true"></span> Завантаження фрагів…</div>
	{:else if frags.length === 0}
		<div class="empty-state">
			<strong>Фрагів ще немає</strong>
			Створіть перший фраг формою вище
		</div>
	{:else}
		<div class="table-wrap">
			<table class="data-table">
				<thead>
					<tr>
						<th>ID</th>
						<th>Раунд</th>
						<th>Вбивця</th>
						<th>Жертва</th>
						<th>Зброя</th>
						<th>Час</th>
						<th class="num">Дії</th>
					</tr>
				</thead>
				<tbody>
					{#each frags as frag (frag.id)}
						<tr class:editing-row={editingId === frag.id}>
							<td class="mono">{frag.id}</td>
							<td><span class="round-id">#{frag.round_id}</span></td>
							<td>
								{#if frag.killer_name}
									{frag.killer_name}
								{:else}
									<span class="text-muted">— (оточення)</span>
								{/if}
							</td>
							<td>{frag.victim_name}</td>
							<td><span class="badge badge--weapon">{frag.weapon}</span></td>
							<td class="nowrap">{formatDateTime(frag.time)}</td>
							<td>
								<div class="actions">
									<button
										class="btn btn--ghost btn--sm"
										type="button"
										onclick={() => startEdit(frag)}
									>
										Редагувати
									</button>
									<button
										class="btn btn--danger btn--sm"
										type="button"
										onclick={() => removeFrag(frag)}
										disabled={deletingId === frag.id}
									>
										{deletingId === frag.id ? '…' : 'Видалити'}
									</button>
								</div>
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	{/if}
</section>
