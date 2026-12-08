# RoboAssembly

**Website: https://jixianwu.com/roboassembly-dashboard/**

Static website for RoboAssembly, an agent harness for physical assembly (NYU). Layout follows the suites page of the
Embodied First Exam benchmark site; all content here is RoboAssembly's own and is filled in as the project grows.

- `suites/` is the main page. Suites are listed in `data/suites.json` (name, section, tags, description, image,
  tasks, tests, robot, href); empty fields show as placeholders.
- `leaderboard/`, `tasks/`, `runs/`, `blogs/`, `contribute/` are placeholder pages.
- `assets/site.css` and `assets/site.js` hold the shared style, nav and rendering. No build step.

## Where this lives

The site source is the `website` branch of the team repo https://github.com/jingz6676/RoboAssembly
(this branch holds only the website, at its root; the research code stays on the other branches).
Published by GitHub Pages from the `website` branch root (`.nojekyll`, no build step).
Older home, kept for history: https://github.com/Ricardo520nono/roboassembly-dashboard

## How to contribute

1. `git clone -b website https://github.com/jingz6676/RoboAssembly roboassembly-website`
2. Make a branch from `website` (e.g. `web/<your-name>-<topic>`), edit, preview locally (below).
3. Push and open a PR into `website`. Small fixes can be pushed to `website` directly.
4. Pull before you start (`git pull --rebase origin website`); several people edit `data/suites.json`.

Where things go:
- New suite: add an entry to `data/suites.json` and a page under `suites/<suite>/`.
- New task: `tasks/<task-id>/index.html` (copy an existing task page) + media in `media/<task-id>/`.
- Shared style/nav: `assets/site.css`, `assets/site.js`. Keep links relative (`../`), the site may be served from a sub-path.
- Keep videos small (H.264 mp4, a few MB each); GitHub rejects files over 100 MB.
Preview locally: `python3 -m http.server` in this folder, then open http://localhost:8000/suites/.
