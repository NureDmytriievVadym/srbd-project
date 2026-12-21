/**
 * Типи даних, що повертає REST API (див. docs/API.md).
 */

export interface PlayerBase {
	id: number;
	name: string;
	best_weapon: string | null;
	created_at: string;
}

/** Елемент списку /api/players. */
export interface Player extends PlayerBase {
	frag_count: number;
}

export interface PlayersResponse {
	items: Player[];
	total: number;
}

export interface PlayerPayload {
	name: string;
	best_weapon: string | null;
}

export interface Round {
	id: number;
	match_id: number;
	start_time: string;
	end_time: string | null;
	winner_team: string | null;
	game_map: string;
	gamemode: string;
}

export interface RoundsResponse {
	items: Round[];
}

/** Раунд у детальній картці гравця (з його участю). */
export interface PlayerRound {
	id: number;
	match_id: number;
	start_time: string;
	end_time: string | null;
	winner_team: string | null;
	/** Необов'язкові: контракт детальної картки їх не гарантує. */
	game_map?: string;
	gamemode?: string;
	score: number;
	team: string;
	is_winner: boolean | null;
	frag_count: number;
}

export type FragRole = 'kill' | 'death';

/** Фраг у детальній картці гравця. */
export interface PlayerFrag {
	id: number;
	round_id: number;
	killer_id: number | null;
	victim_id: number;
	weapon: string;
	time: string;
	role: FragRole;
	killer_name: string | null;
	victim_name: string;
}

export interface WeaponStat {
	weapon: string;
	hits: number;
	damage_dealt: number;
}

export interface PlayerTotals {
	kills: number;
	deaths: number;
	rounds: number;
}

/** Відповідь GET /api/players/{id}. */
export interface PlayerDetail {
	player: PlayerBase;
	rounds: PlayerRound[];
	frags: PlayerFrag[];
	weapon_stats: WeaponStat[];
	totals: PlayerTotals;
}

export interface Participant {
	id: number;
	player_id: number | null;
	round_id: number;
	score: number;
	ingame_time_seconds: number;
	team: string;
	is_winner: boolean | null;
}

export interface ParticipantsResponse {
	items: Participant[];
}

/** Фраг у загальному списку /api/frags (з приєднаними іменами). */
export interface Frag {
	id: number;
	round_id: number;
	killer_id: number | null;
	victim_id: number;
	weapon: string;
	time: string;
	killer_name: string | null;
	victim_name: string;
}

export interface FragsResponse {
	items: Frag[];
}

export interface FragPayload {
	round_id: number;
	killer_id: number | null;
	victim_id: number;
	weapon: string;
	time: string | null;
}

export interface UpdateBestWeaponResponse {
	player_id: number;
	best_weapon: string;
	player: PlayerBase;
}

export interface ScalarBestRoundResult {
	function: string;
	player_id: number;
	best_round_id: number;
}

/** Рядок табличної функції: об'єкт {колонка: значення} або масив значень. */
export type TableRow = Record<string, unknown> | unknown[];

/** Відповідь будь-якої табличної функції. */
export interface TableFunctionResult {
	function: string;
	round_id: number;
	rows: TableRow[];
	columns: string[];
}

export type TableFunctionName =
	| 'players-of-round'
	| 'player-frag-count'
	| 'participant-frag-count'
	| 'every-second-participant-frags';

/** Структурована помилка СУБД, яку повертає back-end. */
export interface DbError {
	kind: 'database_user_exception' | 'database_error';
	code: number;
	state: number | null;
	severity: number | null;
	message: string;
	procedure: string | null;
}

export interface HealthResponse {
	status: string;
	database: string;
	server: string;
}

export type CellValue = unknown;
