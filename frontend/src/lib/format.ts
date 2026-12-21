/**
 * Форматування даних для інтерфейсу.
 */

const dateTimeFormatter = new Intl.DateTimeFormat('uk-UA', {
	day: '2-digit',
	month: '2-digit',
	year: 'numeric',
	hour: '2-digit',
	minute: '2-digit'
});

export function formatDateTime(value: string | null | undefined): string {
	if (!value) return '—';
	const date = new Date(value);
	if (Number.isNaN(date.getTime())) return value;
	return dateTimeFormatter.format(date);
}

export function formatTime(value: string | null | undefined): string {
	if (!value) return '—';
	const date = new Date(value);
	if (Number.isNaN(date.getTime())) return value;
	return new Intl.DateTimeFormat('uk-UA', {
		hour: '2-digit',
		minute: '2-digit',
		second: '2-digit'
	}).format(date);
}

/** ISO-рядок з back-end → значення для <input type="datetime-local">. */
export function toLocalInput(value: string | null | undefined): string {
	if (!value) return '';
	return value.replace(' ', 'T').slice(0, 16);
}

/** Значення <input type="datetime-local"> → ISO-рядок для API. */
export function toApiDateTime(value: string): string | null {
	const trimmed = value.trim();
	if (!trimmed) return null;
	// datetime-local дає "YYYY-MM-DDTHH:mm"; SQL Server очікує ISO-рядок.
	return trimmed.length === 16 ? `${trimmed}:00` : trimmed;
}

const isoDateTime = /^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?/;

/** Безпечне відображення значення довільної колонки табличної функції. */
export function formatCell(value: unknown): string {
	if (value === null || value === undefined) return '—';
	if (typeof value === 'boolean') return value ? 'так' : 'ні';
	if (typeof value === 'object') {
		try {
			return JSON.stringify(value);
		} catch {
			return String(value);
		}
	}
	// Дати з БД показуються так само, як в інших таблицях застосунку.
	if (typeof value === 'string' && isoDateTime.test(value)) return formatDateTime(value);
	return String(value);
}
