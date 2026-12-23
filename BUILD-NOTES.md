# Build notes — initial connected version

- Original navy/gold responsive UI retained.
- Mobile vertical feed and industry navigation retained.
- The four research JSON files are combined by data-loader.js before app.js runs.
- Raw RSS signals are stored separately from curated opportunity records.
- The collector uses Python standard library only.
- GitHub Actions schedule: every two hours, best effort; manual workflow dispatch is also enabled.
- Site deployment requires GitHub Pages source to be set to GitHub Actions under repository Settings → Pages.
- No paid APIs or keys are used by this version.
- Social/video/podcast ingestion and automated evidence validation are not implemented. New signals remain pending human review.
