// @ts-check
import { readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLinksValidator from 'starlight-links-validator';

// GitHub Pages serves project sites from https://<owner>.github.io/<repo>/.
// The deploy workflow sets SITE and BASE from the repository it runs in, so
// nothing here needs editing if the repo is renamed or moved to another owner.
// Locally both are unset and the site is served from the root.
// The same build works at https://hearts360.org/toolkit with
// SITE=https://hearts360.org BASE=/toolkit.
const site = process.env.SITE;
const base = process.env.BASE ?? '/';

// Search analytics. Off while siteId is empty. See "Search analytics" in README.md.
// provider: 'plausible' or 'goatcounter'.
// siteId: the Plausible domain (for example 'hearts360.org') or the GoatCounter
// code (the 'xyz' in xyz.goatcounter.com).
const searchAnalytics = {
	provider: process.env.SEARCH_ANALYTICS_PROVIDER ?? 'plausible',
	siteId: process.env.SEARCH_ANALYTICS_SITE_ID ?? '',
};

/** @returns {import('@astrojs/starlight/types').StarlightUserConfig['head']} */
function analyticsHead() {
	const { provider, siteId } = searchAnalytics;
	if (!siteId) return [];
	const script = readFileSync(new URL('./src/analytics/search-analytics.js', import.meta.url), 'utf8');
	const providerTag =
		provider === 'goatcounter'
			? {
					tag: /** @type {const} */ ('script'),
					attrs: {
						async: true,
						src: 'https://gc.zgo.at/count.js',
						'data-goatcounter': `https://${siteId}.goatcounter.com/count`,
					},
				}
			: {
					tag: /** @type {const} */ ('script'),
					attrs: { defer: true, src: 'https://plausible.io/js/script.js', 'data-domain': siteId },
				};
	return [
		providerTag,
		{
			tag: 'script',
			attrs: { 'data-provider': provider },
			content: script,
		},
	];
}

// https://astro.build/config
export default defineConfig({
	site,
	base,
	trailingSlash: 'always',
	integrations: [
		starlight({
			title: 'HEARTS360 Toolkit',
			logo: { src: './src/assets/hearts360-logo.svg', alt: '' },
			favicon: '/hearts360-icon.svg',
			editLink: {
				baseUrl: 'https://github.com/simpledotorg/experimental-hearts360-toolkit-docs/edit/main/',
			},
			lastUpdated: true,
			customCss: ['./src/styles/custom.css'],
			components: {
				Banner: './src/components/overrides/Banner.astro',
				MarkdownContent: './src/components/overrides/MarkdownContent.astro',
			},
			head: [
				// This is a preview. Keep it out of search engines until it is published.
				{ tag: 'meta', attrs: { name: 'robots', content: 'noindex, nofollow' } },
				...(analyticsHead() ?? []),
			],
			plugins: [
				starlightLinksValidator({
					// Pages link to each other with relative links, so that the same
					// build works under any base path. scripts/check-links.mjs checks
					// those links and their anchors in the built site.
					errorOnRelativeLinks: false,
					// The install pages link to http://localhost:3000 and similar on purpose.
					errorOnLocalLinks: false,
				}),
			],
			sidebar: [
				{
					label: 'Start here',
					items: [{ label: 'Home', slug: 'index' }],
				},
				{
					label: 'Install',
					items: [
						{ label: 'Install a leaf node', slug: 'install/leaf-node' },
						{ label: 'Upload patient data', slug: 'install/upload-patient-data' },
						{ label: 'Set up a central node', slug: 'install/central-node' },
					],
				},
				{
					label: 'Run a national dashboard',
					items: [
						{ label: 'Data sources', slug: 'admin/data-sources' },
						{ label: 'Restrict indicators', slug: 'admin/restrict-indicators' },
						{
							label: 'Org unit mapping',
							items: [
								{ label: 'Org unit mapping', slug: 'admin/org-unit-mapping' },
								{ label: 'Mapping examples', slug: 'admin/org-unit-mapping/examples' },
								{ label: 'mapping.yaml reference', slug: 'admin/org-unit-mapping/reference' },
							],
						},
						{ label: 'User access and teams', slug: 'admin/user-access' },
						{ label: 'Logo, icon and title', slug: 'admin/branding' },
					],
				},
				{
					label: 'Read the dashboard',
					items: [{ label: 'Screening and Treatment cascades', slug: 'dashboards/cascades' }],
				},
				{
					label: 'Send data to a national dashboard',
					items: [
						{ label: 'Send data: start here', slug: 'send-data' },
						{ label: 'File format (v3)', slug: 'send-data/format-v3' },
						{ label: 'File format (v2)', slug: 'send-data/format-v2' },
						{ label: 'Indicator list', slug: 'send-data/indicators' },
						{ label: 'Common questions', slug: 'send-data/common-questions' },
					],
				},
				{
					label: 'Fix a problem',
					items: [
						{ label: 'Fix a failed import', slug: 'fix' },
						{ label: 'Messages about your file', slug: 'fix/file-errors' },
						{ label: 'Messages for admins', slug: 'fix/admin-errors' },
						{ label: 'Numbers are missing', slug: 'fix/missing-numbers' },
						{ label: 'Leaf node export errors', slug: 'fix/leaf-export-errors' },
					],
				},
				{
					label: 'Releases',
					items: [
						{ label: 'Releases and upgrades', slug: 'releases' },
						{
							label: 'Release 0.8.0',
							collapsed: false,
							items: [
								{ label: 'What is new in 0.8.0', slug: 'releases/0-8-0' },
								{ label: 'Upgrade to 0.8.0', slug: 'releases/0-8-0/upgrade' },
								{ label: 'Roll back to 0.7.0', slug: 'releases/0-8-0/roll-back' },
							],
						},
						{
							label: 'Earlier upgrades',
							collapsed: true,
							items: [
								{ label: 'Upgrade to 0.7.0', slug: 'releases/upgrade-0-7-0' },
								{ label: 'Upgrade to 0.6.1', slug: 'releases/upgrade-0-6-1' },
							],
						},
					],
				},
				// Pages that were on the site before the 0.8.0 docs. Kept as they are.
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
						// Each item here is one entry in the navigation menu.
						{ label: 'Example Guide', slug: 'guides/example' },
						{ label: 'Example Checklist', slug: 'guides/checklist-example' },
					],
				},
				{
					label: 'Reference',
					items: [{ autogenerate: { directory: 'reference' } }],
				},
			],
		}),
	],
});
