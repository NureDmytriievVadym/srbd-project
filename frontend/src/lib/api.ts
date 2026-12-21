/**
 * Типізований клієнт REST API.
 *
 * Базовий URL задається змінною середовища VITE_API_BASE_URL
 * (за замовчуванням http://localhost:8000). Усі методи звертаються до
 * ендпоінтів з префіксом /api, описаних у docs/API.md.
 */

import type {
	DbError,
	Frag,
	FragPayload,
	FragsResponse,
	HealthResponse,
	ParticipantsResponse,
	Player,
	PlayerBase,
	PlayerDetail,
	PlayerPayload,
	PlayersResponse,
	RoundsResponse,
	ScalarBestRoundResult,
	TableFunctionName,
	TableFunctionResult,
	UpdateBestWeaponResponse
} from '$lib/types';

export const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000').replace(
	/\/+$/,
	''
);

export class ApiError extends Error {
	readonly status: number;
	/** Структурована помилка СУБД (якщо back-end її повернув). */
	readonly error?: DbError;

	constructor(status: number, message: string, dbError?: DbError) {
		super(message);
		this.name = 'ApiError';
		this.status = status;
		this.error = dbError;
	}
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function extractMessage(body: unknown, status: number): string {
	if (isRecord(body)) {
		const detail = body.detail;
		if (typeof detail === 'string' && detail.trim()) return detail;
		if (Array.isArray(detail)) {
			const messages = detail.map((item) => {
				if (typeof item === 'string') return item;
				if (isRecord(item) && typeof item.msg === 'string') return item.msg;
				return JSON.stringify(item);
			});
			if (messages.length) return messages.join('; ');
		}
		if (typeof body.message === 'string' && body.message.trim()) return body.message;
	}
	if (typeof body === 'string' && body.trim()) return body;
	return `Помилка запиту (HTTP ${status})`;
}

function extractDbError(body: unknown): DbError | undefined {
	if (!isRecord(body) || !isRecord(body.error)) return undefined;
	const raw = body.error;
	if (typeof raw.code !== 'number' || typeof raw.message !== 'string') return undefined;

	return {
		kind: raw.kind === 'database_user_exception' ? 'database_user_exception' : 'database_error',
		code: raw.code,
		state: typeof raw.state === 'number' ? raw.state : null,
		severity: typeof raw.severity === 'number' ? raw.severity : null,
		message: raw.message,
		procedure: typeof raw.procedure === 'string' ? raw.procedure : null
	};
}

/** Перетворює будь-яку помилку на ApiError для ErrorBanner. */
export function toApiError(value: unknown): ApiError {
	if (value instanceof ApiError) return value;
	if (value instanceof Error) {
		if (value instanceof TypeError) {
			return new ApiError(
				0,
				`Не вдалося з’єднатися з API за адресою ${API_BASE}. Перевірте, чи запущено FastAPI.`
			);
		}
		return new ApiError(0, value.message);
	}
	return new ApiError(0, 'Невідома помилка');
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
	const headers = new Headers(init.headers);
	headers.set('Accept', 'application/json');
	if (init.body !== undefined && !headers.has('Content-Type')) {
		headers.set('Content-Type', 'application/json');
	}

	let response: Response;
	try {
		response = await fetch(`${API_BASE}${path}`, { ...init, headers });
	} catch {
		throw new ApiError(
			0,
			`Не вдалося з’єднатися з API за адресою ${API_BASE}. Перевірте, чи запущено FastAPI.`
		);
	}

	if (response.status === 204) {
		return undefined as T;
	}

	const text = await response.text();
	let body: unknown = null;
	if (text) {
		try {
			body = JSON.parse(text);
		} catch {
			body = text;
		}
	}

	if (!response.ok) {
		throw new ApiError(response.status, extractMessage(body, response.status), extractDbError(body));
	}

	return body as T;
}

function query(params: Record<string, string | number | undefined | null>): string {
	const search = new URLSearchParams();
	for (const [key, value] of Object.entries(params)) {
		if (value !== undefined && value !== null && value !== '') {
			search.set(key, String(value));
		}
	}
	const result = search.toString();
	return result ? `?${result}` : '';
}

/* ------------------------------------------------------------------ */
/* Гравці                                                             */
/* ------------------------------------------------------------------ */

export function getPlayers(params?: {
	search?: string;
	limit?: number;
	offset?: number;
}): Promise<PlayersResponse> {
	return request<PlayersResponse>(
		`/api/players${query({
			search: params?.search,
			limit: params?.limit ?? 100,
			offset: params?.offset ?? 0
		})}`
	);
}

export function getPlayer(id: number): Promise<PlayerDetail> {
	return request<PlayerDetail>(`/api/players/${encodeURIComponent(String(id))}`);
}

export function createPlayer(payload: PlayerPayload): Promise<PlayerBase> {
	return request<PlayerBase>('/api/players', {
		method: 'POST',
		body: JSON.stringify(payload)
	});
}

export function updatePlayer(id: number, payload: PlayerPayload): Promise<PlayerBase> {
	return request<PlayerBase>(`/api/players/${encodeURIComponent(String(id))}`, {
		method: 'PUT',
		body: JSON.stringify(payload)
	});
}

export function deletePlayer(id: number): Promise<void> {
	return request<void>(`/api/players/${encodeURIComponent(String(id))}`, {
		method: 'DELETE'
	});
}

/* ------------------------------------------------------------------ */
/* Раунди та учасники                                                 */
/* ------------------------------------------------------------------ */

export function getRounds(): Promise<RoundsResponse> {
	return request<RoundsResponse>('/api/rounds');
}

export function getParticipants(roundId?: number): Promise<ParticipantsResponse> {
	return request<ParticipantsResponse>(`/api/participants${query({ round_id: roundId })}`);
}

/* ------------------------------------------------------------------ */
/* Фраги                                                              */
/* ------------------------------------------------------------------ */

export function getFrags(params?: { round_id?: number }): Promise<FragsResponse> {
	return request<FragsResponse>(`/api/frags${query({ round_id: params?.round_id })}`);
}

export function createFrag(payload: FragPayload): Promise<Frag> {
	return request<Frag>('/api/frags', {
		method: 'POST',
		body: JSON.stringify(payload)
	});
}

export function updateFrag(id: number, payload: FragPayload): Promise<Frag> {
	return request<Frag>(`/api/frags/${encodeURIComponent(String(id))}`, {
		method: 'PUT',
		body: JSON.stringify(payload)
	});
}

export function deleteFrag(id: number): Promise<void> {
	return request<void>(`/api/frags/${encodeURIComponent(String(id))}`, {
		method: 'DELETE'
	});
}

/* ------------------------------------------------------------------ */
/* Збережена процедура                                                */
/* ------------------------------------------------------------------ */

export function updatePlayerBestWeapon(playerId: number): Promise<UpdateBestWeaponResponse> {
	return request<UpdateBestWeaponResponse>('/api/procedures/update-best-weapon', {
		method: 'POST',
		body: JSON.stringify({ player_id: playerId })
	});
}

/* ------------------------------------------------------------------ */
/* Функції БД                                                         */
/* ------------------------------------------------------------------ */

export function getScalarBestRound(playerId: number): Promise<ScalarBestRoundResult> {
	return request<ScalarBestRoundResult>(
		`/api/functions/scalar/best-round/${encodeURIComponent(String(playerId))}`
	);
}

const TABLE_FUNCTION_PATHS: Record<TableFunctionName, string> = {
	'players-of-round': 'players-of-round',
	'player-frag-count': 'player-frag-count',
	'participant-frag-count': 'participant-frag-count',
	'every-second-participant-frags': 'every-second-participant-frags'
};

export function getTableFunction(
	name: TableFunctionName,
	roundId: number
): Promise<TableFunctionResult> {
	return request<TableFunctionResult>(
		`/api/functions/table/${TABLE_FUNCTION_PATHS[name]}${query({ round_id: roundId })}`
	);
}

export function getPlayersOfRound(roundId: number): Promise<TableFunctionResult> {
	return getTableFunction('players-of-round', roundId);
}

export function getPlayerFragCount(roundId: number): Promise<TableFunctionResult> {
	return getTableFunction('player-frag-count', roundId);
}

export function getParticipantFragCount(roundId: number): Promise<TableFunctionResult> {
	return getTableFunction('participant-frag-count', roundId);
}

export function getEverySecondParticipantFrags(roundId: number): Promise<TableFunctionResult> {
	return getTableFunction('every-second-participant-frags', roundId);
}

/* ------------------------------------------------------------------ */
/* Службове                                                           */
/* ------------------------------------------------------------------ */

export function getHealth(): Promise<HealthResponse> {
	return request<HealthResponse>('/api/health');
}

/** Група методів для зручного використання у компонентах. */
export const api = {
	health: getHealth,
	players: {
		list: getPlayers,
		get: getPlayer,
		create: createPlayer,
		update: updatePlayer,
		remove: deletePlayer
	},
	rounds: {
		list: getRounds
	},
	participants: {
		list: getParticipants
	},
	frags: {
		list: getFrags,
		create: createFrag,
		update: updateFrag,
		remove: deleteFrag
	},
	procedures: {
		updateBestWeapon: updatePlayerBestWeapon
	},
	functions: {
		scalarBestRound: getScalarBestRound,
		table: getTableFunction,
		playersOfRound: getPlayersOfRound,
		playerFragCount: getPlayerFragCount,
		participantFragCount: getParticipantFragCount,
		everySecondParticipantFrags: getEverySecondParticipantFrags
	}
};
