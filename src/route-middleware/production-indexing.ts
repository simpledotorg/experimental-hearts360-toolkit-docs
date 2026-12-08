import { defineRouteMiddleware } from '@astrojs/starlight/route-data';

// Used only when DEPLOY_TARGET=production (see astro.config.mjs).
// Removes every <meta name="robots"> tag, including the noindex that pages set
// in their frontmatter, so the published site can be indexed.
export const onRequest = defineRouteMiddleware((context) => {
	const route = context.locals.starlightRoute;
	route.head = route.head.filter(
		(entry) => !(entry.tag === 'meta' && String(entry.attrs?.name ?? '').toLowerCase() === 'robots'),
	);
});
