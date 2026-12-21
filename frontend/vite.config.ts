import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [sveltekit()],
	server: {
		host: true,
		port: 5173,
		// Дозволяємо доступ до dev-сервера з інших контейнерів/хостів (Vite 7)
		allowedHosts: ['localhost', '127.0.0.1', 'host.docker.internal', 'playerstats-frontend']
	}
});
