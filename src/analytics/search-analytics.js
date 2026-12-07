// Search analytics for the docs site. Off by default.
//
// astro.config.mjs adds this script to every page only when a site ID is set
// (see "Search analytics" in README.md). It reads its settings from the
// data attributes of its own <script> tag:
//   data-provider: "plausible" or "goatcounter"
//
// It sends one custom event for each search term, after the reader stops
// typing for 1.5 seconds. The event carries the term and whether the search
// found anything. Terms shorter than 3 characters are not sent.
(() => {
	const script = document.currentScript;
	const provider = script?.dataset.provider;
	if (!provider) return;

	const DEBOUNCE_MS = 1500;
	const MIN_LENGTH = 3;
	let timer;
	let lastSent = '';

	function send(term, noResults) {
		if (provider === 'plausible' && typeof window.plausible === 'function') {
			window.plausible('Search', { props: { term, results: noResults ? 'none' : 'some' } });
		} else if (provider === 'goatcounter' && window.goatcounter?.count) {
			window.goatcounter.count({
				path: `search${noResults ? '-no-results' : ''}/${term}`,
				title: term,
				event: true,
			});
		}
	}

	function check(input) {
		const term = input.value.trim().toLowerCase().slice(0, 100);
		if (term.length < MIN_LENGTH || term === lastSent) return;
		const root = input.closest('.pagefind-ui') ?? document;
		const results = root.querySelectorAll('.pagefind-ui__result').length;
		lastSent = term;
		send(term, results === 0);
	}

	document.addEventListener('input', (event) => {
		const input = event.target;
		if (!(input instanceof HTMLInputElement)) return;
		if (!input.classList.contains('pagefind-ui__search-input')) return;
		clearTimeout(timer);
		timer = setTimeout(() => check(input), DEBOUNCE_MS);
	});
})();
