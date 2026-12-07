# HEARTS360 Toolkit documentation

The documentation site for the HEARTS360 Toolkit 0.8.0, built with [Astro Starlight](https://starlight.astro.build).

## Commands

Run these from the root of the project.

| Command | What it does |
| :-- | :-- |
| `npm install` | Installs the dependencies |
| `npm run dev` | Starts a local server at `localhost:4321` |
| `npm run build` | Builds the site to `./dist/` and checks absolute links |
| `npm run check-links` | Checks every relative link and anchor in `./dist/`. Run it after a build. |
| `npm run preview` | Serves the built site locally |

## Where things are

| Path | What it holds |
| :-- | :-- |
| `src/content/docs/` | The pages. The folder path is the page's URL. |
| `astro.config.mjs` | The sidebar, the site-wide settings and the search analytics switch |
| `src/data/media.json` | Alt text and caption for every screenshot and video, by id |
| `src/assets/media/<id>.png` | Screenshots. A page shows one with `<Shot id="<id>" />`. |
| `public/media/<id>.mp4` | Videos. A page shows one with `<Video id="<id>" />`. |
| `public/downloads/` | CSV templates, a `metadata.json` template and sample zips for senders |
| `scripts/check-links.mjs` | The link and anchor check for the built site |
| `scripts/media/` | The scripts that capture the screenshots and videos from a test node |

## Base path

The deploy workflow sets `SITE` and `BASE` from the repository it runs in. Pages link to each other with relative links, so the same build also works under another base path, for example:

```sh
SITE=https://hearts360.org BASE=/toolkit npm run build
BASE=/toolkit npm run check-links
```

## Screenshots and videos

A page refers to media by id. If the file is not there yet, the page still builds and shows a short "Image to come" note, and the build log lists the id as `[media] missing`. To add a file, save it under its id and build again:

- a screenshot as `src/assets/media/<id>.png` (`.jpg` and `.webp` also work)
- a video as `public/media/<id>.mp4`, H.264, with no sound

The home page hero picture is `src/assets/hero.png`, a laptop and phone mockup of the Hypertension dashboard on a transparent background. To change it, replace that file. The layout is in `src/components/overrides/Hero.astro` and the "Home page" part of `src/styles/custom.css`. If the file is missing, the hero shows the text alone.

## Search keywords

Each page can have a `keywords` list in its frontmatter. The list is not shown on the page. It is rendered as a visually hidden line with `data-pagefind-weight="2"` (see `src/components/overrides/MarkdownContent.astro`), so a search for a synonym finds the page. It is also written into the page's `keywords` meta tag.

## Search analytics

Search analytics are off by default. When they are on, the site sends one custom event for each search term, after the reader stops typing, with a flag that says whether the search found anything. The script is `src/analytics/search-analytics.js`.

To turn it on, set a site ID when you build. You can use [Plausible](https://plausible.io) or [GoatCounter](https://www.goatcounter.com):

```sh
# Plausible: the site ID is the domain you registered in Plausible
SEARCH_ANALYTICS_SITE_ID=hearts360.org npm run build

# GoatCounter: the site ID is the code in <code>.goatcounter.com
SEARCH_ANALYTICS_PROVIDER=goatcounter SEARCH_ANALYTICS_SITE_ID=<code> npm run build
```

You can also write the values in `searchAnalytics` in `astro.config.mjs`. In Plausible, the events arrive as the custom event `Search` with the properties `term` and `results` (`some` or `none`). In GoatCounter they arrive as events under `search/<term>` and `search-no-results/<term>`. Search terms are typed by readers, so check your privacy notice before you turn this on.

## Indexing

The site is a preview. Every page has `<meta name="robots" content="noindex, nofollow">`, set in `head` in `astro.config.mjs`. Remove that entry, and the same entry in each page's frontmatter, when the site goes live.
