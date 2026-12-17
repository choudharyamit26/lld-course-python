// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
	site: 'https://choudharyamit26.github.io',
	base: '/lld-course-python',
	integrations: [
		starlight({
			title: 'LLD in Python',
			description:
				'Learn low level design in Python: SOLID, design patterns and machine-coding problems, with runnable code and tests.',
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/choudharyamit26/lld-course-python' },
			],
			sidebar: [
				{ label: 'Part 1 — Game engine', items: [{ autogenerate: { directory: 'part1-game-engine' } }] },
				{ label: 'Part 2 — Machine coding', items: [{ autogenerate: { directory: 'part2-machine-coding' } }] },
				{ label: 'Part 3 — Practice', items: [{ autogenerate: { directory: 'part3-practice' } }] },
				{ label: 'Cheat sheet', slug: 'cheatsheet' },
			],
		}),
	],
});
