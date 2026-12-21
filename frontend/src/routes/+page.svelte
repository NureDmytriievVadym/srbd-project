<script lang="ts">
	import { onMount } from 'svelte';
	import { api, toApiError, type ApiError } from '$lib/api';
	import type { Player } from '$lib/types';
	import { formatDateTime } from '$lib/format';
	import ErrorBanner from '$lib/components/ErrorBanner.svelte';
	import Icon from '$lib/components/Icon.svelte';

	let players = $state<Player[]>([]);
	let total = $state(0);
	let loading = $state(true);
	let error = $state<ApiError | null>(null);

	let search = $state('');

	let showAdd = $state(false);
	let newName = $state('');
	let newWeapon = $state('');
	let saving = $state(false);

	let editingId = $state<number | null>(null);
	let editName = $state('');
	let editWeapon = $state('');
	let editSaving = $state(false);
	let deletingId = $state<number | null>(null);

	onMount(() => {
		void loadPlayers();
	});

	async function loadPlayers(): Promise<void> {
		loading = true;
		error = null;
		try {
			const result = await api.players.list({ search: search.trim(), limit: 100 });
			players = result.items;
			total = result.total;
		} catch (cause) {
			error = toApiError(cause);
		} finally {
			loading = false;
		}
	}

	function handleSearch(event: SubmitEvent): void {
		event.preventDefault();
		void loadPlayers();
	}

	function resetSearch(): void {
		search = '';
		void loadPlayers();
	}

	function openAddForm(): void {
		showAdd = true;
		error = null;
	}

	function cancelAdd(): void {
		showAdd = false;
		newName = '';
		newWeapon = '';
	}

	async function handleCreate(event: SubmitEvent): Promise<void> {
		event.preventDefault();
		if (saving || !newName.trim()) return;

		saving = true;
		error = null;
		try {
			await api.players.create({
				name: newName.trim(),
				best_weapon: newWeapon.trim() || null
			});
			newName = '';
			newWeapon = '';
			showAdd = false;
			await loadPlayers();
		} catch (cause) {
			error = toApiError(cause);
		} finally {
			saving = false;
		}
	}

	function startEdit(player: Player): void {
		editingId = player.id;
		editName = player.name;
		editWeapon = player.best_weapon ?? '';
		error = null;
	}

	function cancelEdit(): void {
		editingId = null;
		editName = '';
		editWeapon = '';
	}

	async function saveEdit(player: Player): Promise<void> {
		if (!editName.trim() || editSaving) return;
		editSaving = true;
		error = null;
		try {
			await api.players.update(player.id, {
				name: editName.trim(),
				best_weapon: editWeapon.trim() || null
			});
			editingId = null;
			await loadPlayers();
		} catch (cause) {
			error = toApiError(cause);
		} finally {
			editSaving = false;
		}
	}

	async function removePlayer(player: Player): Promise<void> {
		const confirmed = window.confirm(
			`Видалити гравця «${player.name}» (id ${player.id})?\nПов'язані учасники раундів отримають player_id = NULL.`
		);
		if (!confirmed) return;

		deletingId = player.id;
		error = null;
		try {
			await api.players.remove(player.id);
			await loadPlayers();
		} catch (cause) {
			error = toApiError(cause);
		} finally {
			deletingId = null;
		}
	}
</script>

<div class="page-head">
	<div>
		<h1>Гравці</h1>
		<p>Гравці та кількість їхніх фрагів. Натисніть на ім'я, щоб відкрити картку гравця</p>
	</div>
	<button class="btn" type="button" onclick={openAddForm}>
		<Icon name="plus" /> Додати гравця
	</button>
</div>

<ErrorBanner {error} onDismiss={() => (error = null)} />

{#if showAdd}
	<section class="card" style="margin-bottom:20px">
		<div class="card__head">
			<div>
				<h2 class="card__title">Новий гравець</h2>
			</div>
			<button class="btn btn--ghost btn--sm" type="button" onclick={cancelAdd}>Скасувати</button>
		</div>

		<form onsubmit={handleCreate}>
			<div class="form-grid">
				<div class="field">
					<label for="new-name">Ім'я гравця *</label>
					<input
						id="new-name"
						type="text"
						maxlength="64"
						placeholder="Наприклад, s1mple"
						bind:value={newName}
						required
						disabled={saving}
					/>
				</div>
				<div class="field">
					<label for="new-weapon">Найкраща зброя</label>
					<input
						id="new-weapon"
						type="text"
						maxlength="32"
						placeholder="AK-47 (необов'язково)"
						bind:value={newWeapon}
						disabled={saving}
					/>
				</div>
			</div>
			<div class="form-actions">
				<button class="btn" type="submit" disabled={saving || !newName.trim()}>
					{saving ? 'Збереження…' : 'Створити гравця'}
				</button>
				<button class="btn btn--ghost" type="button" onclick={cancelAdd} disabled={saving}>
					Скасувати
				</button>
			</div>
		</form>
	</section>
{/if}

<section class="card">
	<div class="card__head">
		<div>
			<h2 class="card__title">
				Список гравців
				<span class="count-pill">{total}</span>
			</h2>
		</div>

		<form class="search-form" onsubmit={handleSearch} role="search">
			<label class="sr-only" for="player-search">Пошук гравця</label>
			<input
				id="player-search"
				type="search"
				placeholder="Пошук"
				bind:value={search}
				disabled={loading}
			/>
			<button class="btn btn--soft btn--sm" type="submit" disabled={loading}>Знайти</button>
			{#if search}
				<button class="btn btn--ghost btn--sm" type="button" onclick={resetSearch} disabled={loading}>
					Скинути
				</button>
			{/if}
		</form>
	</div>

	{#if loading && players.length === 0}
		<div class="loading"><span class="spinner" aria-hidden="true"></span> Завантаження гравців…</div>
	{:else if players.length === 0}
		<div class="empty-state">
			<strong>{search ? 'Нічого не знайдено' : 'Гравців ще немає'}</strong>
			{search
				? 'Спробуйте змінити пошуковий запит або скинути фільтр.'
				: 'Додайте першого гравця кнопкою «Додати гравця».'}
		</div>
	{:else}
		<div class="table-wrap">
			<table class="data-table">
				<thead>
					<tr>
						<th>ID</th>
						<th>Ім'я</th>
						<th>Найкраща зброя</th>
						<th class="num">Фрагів</th>
						<th>Створено</th>
						<th class="num">Дії</th>
					</tr>
				</thead>
				<tbody>
					{#each players as player (player.id)}
						{#if editingId === player.id}
							<tr>
								<td class="mono">{player.id}</td>
								<td>
									<input
										type="text"
										aria-label="Ім'я гравця"
										maxlength="64"
										bind:value={editName}
										disabled={editSaving}
									/>
								</td>
								<td>
									<input
										type="text"
										aria-label="Найкраща зброя"
										maxlength="32"
										placeholder="—"
										bind:value={editWeapon}
										disabled={editSaving}
									/>
								</td>
								<td class="num">{player.frag_count}</td>
								<td class="nowrap">{formatDateTime(player.created_at)}</td>
								<td>
									<div class="actions">
										<button
											class="btn btn--soft btn--sm"
											type="button"
											onclick={() => saveEdit(player)}
											disabled={editSaving || !editName.trim()}
										>
											{editSaving ? '…' : 'Зберегти'}
										</button>
										<button
											class="btn btn--ghost btn--sm"
											type="button"
											onclick={cancelEdit}
											disabled={editSaving}
										>
											Скасувати
										</button>
									</div>
								</td>
							</tr>
						{:else}
							<tr>
								<td class="mono">{player.id}</td>
								<td>
									<a class="player-link" href={`/players/${player.id}`}>{player.name}</a>
								</td>
								<td>
									{#if player.best_weapon}
										<span class="badge badge--weapon">{player.best_weapon}</span>
									{:else}
										<span class="text-muted">—</span>
									{/if}
								</td>
								<td class="num">{player.frag_count}</td>
								<td class="nowrap">{formatDateTime(player.created_at)}</td>
								<td>
									<div class="actions">
										<a class="btn btn--ghost btn--sm" href={`/players/${player.id}`}>Деталі</a>
										<button
											class="btn btn--ghost btn--sm"
											type="button"
											onclick={() => startEdit(player)}
										>
											Редагувати
										</button>
										<button
											class="btn btn--danger btn--sm"
											type="button"
											onclick={() => removePlayer(player)}
											disabled={deletingId === player.id}
										>
											{deletingId === player.id ? '…' : 'Видалити'}
										</button>
									</div>
								</td>
							</tr>
						{/if}
					{/each}
				</tbody>
			</table>
		</div>
	{/if}
</section>
