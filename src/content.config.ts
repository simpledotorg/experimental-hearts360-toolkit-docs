import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';

export const collections = {
	docs: defineCollection({
		loader: docsLoader(),
		schema: docsSchema({
			extend: z.object({
				// Search words and synonyms. Rendered as a hidden, weighted line for
				// Pagefind by src/components/overrides/MarkdownContent.astro.
				keywords: z.array(z.string()).optional(),
				// Short items shown in the installation-guide checklist for this step.
				checklist: z.array(z.string()).optional(),
			}),
		}),
	}),
};
