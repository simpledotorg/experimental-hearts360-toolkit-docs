// @ts-check
import { readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLinksValidator from 'starlight-links-validator';

// GitHub Pages serves project sites from https://<owner>.github.io/<repo>/.
// The deploy workflow sets SITE and BASE from the repository it runs in, so
// nothing here needs editing if the repo is renamed or moved to another owner.
// Locally both are unset and the site is served from the root.
// The same build works at https://hearts360.org/toolkit/docs with
// SITE=https://hearts360.org BASE=/toolkit/docs.
const site = process.env.SITE;
const base = process.env.BASE ?? '/';

// DEPLOY_TARGET=production is set only by the "Deploy to hearts360.org" workflow
// (.github/workflows/deploy-hearts360.yml). It lets search engines index the site.
// Every other build (the github.io preview, local builds) keeps
// <meta name="robots" content="noindex, nofollow"> on every page.
const production = process.env.DEPLOY_TARGET === 'production';

// Social share preview (WhatsApp, Slack, LinkedIn). The image URL is built from
// SITE and BASE, so it is right on the github.io preview and under /toolkit/docs.
// Without SITE (a local build) the path stays relative to the site root.
const baseWithSlash = base.endsWith('/') ? base : `${base}/`;
const ogImage = `${site ? site.replace(/\/$/, '') : ''}${baseWithSlash}og-image.png`;
const ogTitle = 'HEARTS360 Toolkit documentation';
const ogDescription =
	'Install, upgrade and send data to the HEARTS360 Toolkit, the open hypertension and diabetes dashboard.';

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
			customCss: ['./src/styles/custom.css', './src/styles/layout.css'],
			// Many pages also set noindex in their own frontmatter. In a production build
			// this middleware removes every robots tag, so no page is left out of search.
			routeMiddleware: production ? ['./src/route-middleware/production-indexing.ts'] : [],
			components: {
				Banner: './src/components/overrides/Banner.astro',
				Hero: './src/components/overrides/Hero.astro',
				MarkdownContent: './src/components/overrides/MarkdownContent.astro',
				// Top-level sidebar groups are shown as the switcher at the top of the sidebar.
				Sidebar: './src/components/Sidebar.astro',
				// "Install with your AI agent" pages show a progress checklist above "On this page".
				TableOfContents: './src/components/TableOfContents.astro',
			},
			head: [
				// A preview build stays out of search engines. A production build has no robots tag.
				...(production ? [] : [{ tag: /** @type {const} */ ('meta'), attrs: { name: 'robots', content: 'noindex, nofollow' } }]),
				{ tag: 'meta', attrs: { property: 'og:type', content: 'website' } },
				{ tag: 'meta', attrs: { property: 'og:title', content: ogTitle } },
				{ tag: 'meta', attrs: { property: 'og:description', content: ogDescription } },
				{ tag: 'meta', attrs: { property: 'og:image', content: ogImage } },
				{ tag: 'meta', attrs: { property: 'og:image:width', content: '1200' } },
				{ tag: 'meta', attrs: { property: 'og:image:height', content: '630' } },
				{ tag: 'meta', attrs: { name: 'twitter:card', content: 'summary_large_image' } },
				{ tag: 'meta', attrs: { name: 'twitter:title', content: ogTitle } },
				{ tag: 'meta', attrs: { name: 'twitter:description', content: ogDescription } },
				{ tag: 'meta', attrs: { name: 'twitter:image', content: ogImage } },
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
				// Each top-level group is a tab in the sidebar switcher (see src/components/Sidebar.astro).
				// Keep exactly two. Groups one level down are collapsed by default.
				{
					label: 'Install with your AI agent',
					items: [
						{ label: 'Before you install', slug: 'installation-guide/pre-installation-setup' },
						{ label: 'Install the toolkit', slug: 'installation-guide/start-the-toolkit' },
						{ label: 'Load the sample file', slug: 'installation-guide/load-the-sample' },
						{ label: 'Map your database tables', slug: 'installation-guide/make-a-file' },
						{ label: 'Load your own file', slug: 'installation-guide/load-your-file' },
						{ label: 'Connect to the national dashboard', slug: 'installation-guide/send-to-national' },
						{ label: 'Send new data every day', slug: 'installation-guide/send-every-day' },
						{
							label: 'References',
							collapsed: true,
							items: [
								{ label: 'Troubleshooting', slug: 'installation-guide/when-something-breaks' },
								{ label: 'Column list', slug: 'installation-guide/column-list' },
							],
						},
					],
				},
				{
					label: 'Documentation',
					items: [
						{
							label: 'Start here',
							collapsed: true,
							items: [
								{ label: 'Home', slug: 'index' },
								{ label: 'Glossary', slug: 'glossary' },
							],
						},
						// Jamie's pages: what to check and arrange before you install.
						{
							label: 'Requirements',
							collapsed: true,
							items: [
								{ label: 'Requirements overview', slug: 'overview' },
								{ label: 'Server and network (leaf node)', slug: 'infrastructure' },
								{ label: 'Patient file: required fields', slug: 'data-elements' },
								{ label: 'Data and patient privacy', slug: 'data-and-privacy' },
								{ label: 'People and data governance', slug: 'people-and-governance' },
								{ label: 'National dashboard: who does what', slug: 'national-dashboard' },
							],
						},
						{
							label: 'Install',
							collapsed: true,
							items: [
								{ label: 'Install a leaf node (one EHR)', slug: 'install/leaf-node' },
								{ label: 'Upload patient data (leaf node)', slug: 'install/upload-patient-data' },
								{ label: 'Refresh dashboard data (leaf node)', slug: 'install/refresh-data' },
								{ label: 'Install a central node (national)', slug: 'install/central-node' },
								{ label: 'Test a central node with sample data', slug: 'install/try-sample-data' },
							],
						},
						{
							label: 'Configure a central node',
							collapsed: true,
							items: [
								{ label: 'Add and manage data sources', slug: 'admin/data-sources' },
								{ label: 'Restrict indicators by source', slug: 'admin/restrict-indicators' },
								{ label: 'Data for the cascade graphs', slug: 'dashboards/cascades' },
								{
									label: 'Org unit mapping (places)',
									items: [
										{ label: 'How mapping works', slug: 'admin/org-unit-mapping' },
										{ label: 'Example rules to copy', slug: 'admin/org-unit-mapping/examples' },
										{ label: 'mapping.yaml rule reference', slug: 'admin/org-unit-mapping/reference' },
									],
								},
								{ label: 'User access by location (teams)', slug: 'admin/user-access' },
								{ label: 'Branding: logo, icon and title', slug: 'admin/branding' },
							],
						},
						{
							label: 'Send aggregate data directly',
							collapsed: true,
							items: [
								{ label: 'Start here: choose a format', slug: 'send-data' },
								{ label: 'Summary file: current format (v3)', slug: 'send-data/format-v3' },
								{ label: 'Summary file: older format (v2)', slug: 'send-data/format-v2' },
								{ label: 'Indicator keys and definitions', slug: 'send-data/indicators' },
								{ label: 'Common questions about sending', slug: 'send-data/common-questions' },
							],
						},
						{
							label: 'Fix a problem',
							collapsed: true,
							items: [
								{ label: 'Failed import: start here', slug: 'fix' },
								{ label: 'File errors (for senders)', slug: 'fix/file-errors' },
								{ label: 'Importer errors (for admins)', slug: 'fix/admin-errors' },
								{ label: 'Missing numbers or "No data"', slug: 'fix/missing-numbers' },
								{ label: 'Leaf node export errors', slug: 'fix/leaf-export-errors' },
							],
						},
						{
							label: 'Releases',
							collapsed: true,
							items: [
								{ label: 'Releases and upgrades', slug: 'releases' },
								{
									label: 'Release 0.8.0',
									collapsed: false,
									items: [
										{ label: 'What is new in 0.8.0', slug: 'releases/0-8-0' },
										{ label: 'Upgrade to 0.8.0 (from 0.7.0)', slug: 'releases/0-8-0/upgrade' },
										{ label: 'Roll back to 0.7.0', slug: 'releases/0-8-0/roll-back' },
									],
								},
								{
									label: 'Earlier upgrades',
									collapsed: true,
									items: [
										{ label: 'Upgrade to 0.7.0 (from 0.6.1)', slug: 'releases/upgrade-0-7-0' },
										{ label: 'Upgrade to 0.6.1 (from 0.6.0)', slug: 'releases/upgrade-0-6-1' },
									],
								},
								// Archived guides from Confluence, kept as written for nodes on older versions.
								{
									label: 'Earlier releases',
									collapsed: true,
									items: [
										{ label: 'Upgrade to 0.6.0 (from 0.5.1)', slug: 'releases/earlier/upgrade-0-6-0' },
										{ label: 'Upgrade a leaf node to 0.6.0', slug: 'releases/earlier/upgrade-0-6-0/leaf-node' },
										{ label: 'Upgrade a central node to 0.6.0', slug: 'releases/earlier/upgrade-0-6-0/central-node' },
										{ label: 'Features in 0.6.0', slug: 'releases/earlier/features-0-6-0' },
										{ label: 'Upgrade to 0.5.1 (from 0.5.0)', slug: 'releases/earlier/upgrade-0-5-1' },
										{ label: 'Upgrade to 0.5.0 (from 0.4.0)', slug: 'releases/earlier/upgrade-0-5-0' },
										{ label: 'Upgrade to 0.4.0 (from 0.3.9)', slug: 'releases/earlier/upgrade-0-4-0' },
									],
								},
							],
						},
						// How to suggest changes to these docs. Not a requirement, so it stands alone at the end.
						{ label: 'Contributing', slug: 'contributing' },
					],
				},
			],
		}),
	],
});
