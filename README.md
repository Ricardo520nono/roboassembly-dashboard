# RoboAssembly

> **Moved.** The site source now lives on the `website` branch of https://github.com/jingz6676/RoboAssembly — edit there.
> This repo only publishes it: `.github/workflows/sync-from-team-repo.yml` pulls that branch every ~10 min
> (or on manual run) and deploys it to jixianwu.com/roboassembly-dashboard. Changes made here are not published.

**Website: https://jixianwu.com/roboassembly-dashboard/**

Static website for RoboAssembly, an agent harness for physical assembly (NYU). Layout follows the suites page of the
Embodied First Exam benchmark site; all content here is RoboAssembly's own and is filled in as the project grows.

- `suites/` is the main page. Suites are listed in `data/suites.json` (name, section, tags, description, image,
  tasks, tests, robot, href); empty fields show as placeholders.
- `leaderboard/`, `tasks/`, `runs/`, `blogs/`, `contribute/` are placeholder pages.
- `assets/site.css` and `assets/site.js` hold the shared style, nav and rendering. No build step.

Published by GitHub Pages from the `main` branch root (`.nojekyll`).
Preview locally: `python3 -m http.server` in this folder, then open http://localhost:8000/suites/.
