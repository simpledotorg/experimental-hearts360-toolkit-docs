// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

// GitHub Pages serves project sites from https://<owner>.github.io/<repo>/.
// The deploy workflow sets SITE and BASE from the repository it runs in, so
// nothing here needs editing if the repo is renamed or moved to another owner.
// Locally both are unset and the site is served from the root.
const site = process.env.SITE;
const base = process.env.BASE ?? '/';

// https://astro.build/config
export default defineConfig({
	site,
	base,
	integrations: [
		starlight({
			title: 'HEARTS360 Toolkit',
			customCss: ['./src/styles/layout.css'],
			components: {
				// Top-level sidebar groups are shown as the switcher at the top of the sidebar.
				Sidebar: './src/components/Sidebar.astro',
			},
			sidebar: [
				{
					label: 'Installation guide',
					items: [
						{ label: 'Pre-installation setup', slug: 'installation-guide/pre-installation-setup' },
						{ label: 'Step 1. Start the toolkit', slug: 'installation-guide/start-the-toolkit' },
					],
				},
				{
					label: 'Documentation',
					items: [
						{
							label: 'Toolkit requirements',
							items: [
								{ label: 'Overview', slug: 'overview' },
								{ label: 'Data and patient privacy', slug: 'data-and-privacy' },
								{ label: 'Data elements needed', slug: 'data-elements' },
								{ label: 'Infrastructure', slug: 'infrastructure' },
								{ label: 'Human resources and governance', slug: 'people-and-governance' },
								{ label: 'National dashboard', slug: 'national-dashboard' },
								{ label: 'Contributing', slug: 'contributing' },
							],
						},
						{
							label: 'Guides',
							items: [
								{ label: 'Example Guide', slug: 'guides/example' },
								{ label: 'Example Checklist', slug: 'guides/checklist-example' },
							],
						},
						{
							label: 'Reference',
							items: [{ autogenerate: { directory: 'reference' } }],
						},
					],
				},
			],
		}),
	],
});
