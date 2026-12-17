# Course website

An [Astro Starlight](https://starlight.astro.build) site that renders the Markdown in this repository.
`scripts/sync-content.mjs` copies each chapter's `README.md` (and the cheat sheet) into `src/content/docs/`
and rewrites links, so the repo stays the single source of truth. Generated pages are git-ignored.

```bash
cd website
npm install
npm run dev      # sync + dev server at http://localhost:4321/lld-course-python/
npm run build    # sync + static build into dist/
```

Pushing to `main` deploys to GitHub Pages via `.github/workflows/deploy-site.yml`.

Live site: https://choudharyamit26.github.io/lld-course-python/
