"""Build the static RoboAssembly site from site_src/suites.json into the repository root (GitHub Pages, no Jekyll).

    python3 site_src/build.py

Every page shares one header and footer. Empty fields render as visible placeholders so the skeleton can be filled in
suite by suite.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "site_src" / "suites.json").read_text())
SUITES = DATA["suites"]
NAME = "RoboAssembly"
TAGLINE = "An assembly exam for embodied agents."
NAV = [("Leaderboard", "leaderboard/"), ("Suites", "suites/"), ("Tasks", "tasks/"), ("Runs", "runs/"),
       ("Blog", "blog/"), ("Contribute", "contribute/")]
TAGS = ["All", "One arm", "Two arms", "Dexterous hand", "Mobile robot", "Humanoid"]
E = html.escape


def ph(text="To be filled"):
    return f'<span class="ph">{E(text)}</span>'


def val(v, empty="To be filled"):
    return E(v) if v else ph(empty)


def page(path, title, body, active=None):
    depth = path.count("/")
    up = "../" * depth
    nav = "".join(f'<a href="{up}{href}"{" class=on" if label == active else ""}>{label}</a>' for label, href in NAV)
    foot_cols = [
        ("The exam", [("Leaderboard", "leaderboard/"), ("Suites", "suites/"), ("Tasks", "tasks/"), ("Runs", "runs/")]),
        ("About", [("Paper", None), ("Blog", "blog/"), ("Contribute", "contribute/")]),
        ("Community", [("GitHub", "https://github.com/Ricardo520nono/roboassembly-dashboard"), ("Contact", None)]),
    ]
    cols = ""
    for head, links in foot_cols:
        items = "".join(
            f'<li><a href="{h if h.startswith("http") else up + h}">{t}</a></li>' if h else f'<li><span class="ph">{t}</span></li>'
            for t, h in links)
        cols += f"<div><h4>{head}</h4><ul>{items}</ul></div>"
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(TAGLINE)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css">
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{up or './'}"><span class="mark">RA</span>{NAME}</a>
  <nav class="nav">{nav}</nav>
  <div class="ext"><span class="ph">arXiv</span><a href="https://github.com/Ricardo520nono/roboassembly-dashboard">GitHub</a></div>
</div></header>
<main>{body}</main>
<footer><div class="wrap cols">
  <div><div class="brand" style="margin-bottom:8px"><span class="mark">RA</span>{NAME}</div><div>{E(TAGLINE)}</div>
  <div style="margin-top:10px;font:12.5px var(--mono)">tasks as of {ph("—")} · results updated {ph("—")}</div></div>
  {cols}
</div></footer>
</body>
</html>
"""
    out = ROOT / path / "index.html" if path else ROOT / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc)


def n_tasks(s):
    return len(s.get("tasks", []))


def suite_card(s, up):
    tags = "".join(f'<span class="badge">{E(t)}</span>' for t in s.get("robot_tags", []))
    return f"""<a class="card" href="{up}suite/{s['slug']}/" data-tags="{E('|'.join(s.get('robot_tags', [])))}">
  <div class="thumb">scene image</div>
  <div class="row"><span class="mono-badge">{E(s['monogram'])}</span><h3>{E(s['name'])}</h3><span class="badge orig">Original</span></div>
  <div class="muted" style="font-size:14.5px">{val(s.get('lead'), 'One-sentence description to be filled')}</div>
  <div class="row" style="margin:10px 0 0;flex-wrap:wrap">{tags}</div>
  <div class="meta">{n_tasks(s)} tasks · {val(s.get('robot'), 'robot TBD')}</div>
</a>"""


def empty_board(n=5, total="—"):
    rows = "".join(f'<div class="r"><span>{i}</span><div class="bar"></div><span>model · harness</span><span>— / {total}</span></div>'
                   for i in range(1, n + 1))
    return f'<div class="empty-rows">{rows}</div>'


# ------------------------------------------------------------------ home
total_tasks = sum(n_tasks(s) for s in SUITES)
home = f"""
<div class="wrap hero">
  <div class="q">Can a coding agent, given only cameras and joint readings, put things together?</div>
  <h1>{NAME}</h1>
  <p class="lead">{E(TAGLINE)} Each task is a frozen simulated assembly scene; the agent drives the robot as its policy and is
  graded on the state it leaves behind.</p>
  <div class="cmd"><span class="p">$ </span>{ph("run command to be filled")}</div>
  <div class="btns"><a class="btn primary" href="leaderboard/">See the leaderboard</a><a class="btn" href="suites/">Browse the suites</a>
  <a class="btn" href="tasks/">Browse the tasks</a><a class="btn" href="contribute/">Contribute</a></div>
</div>
<section><div class="wrap">
  <h2>What's new</h2>
  <div class="callout">No posts yet.</div>
</div></section>
<section><div class="wrap stats">
  <div class="stat"><div class="n">{total_tasks}</div><div class="l">tasks</div></div>
  <div class="stat"><div class="n">{len(SUITES)}</div><div class="l">assembly suites</div></div>
  <div class="stat"><div class="n">{ph('—')}</div><div class="l">robots</div></div>
</div></section>
<section><div class="wrap">
  <h2>Leaderboard</h2>
  <div class="tabs"><span class="tab on">Overall</span><span class="tab">Standard</span><span class="tab">Privileged</span></div>
  {empty_board()}
  <p><a href="leaderboard/">Full leaderboard, per suite →</a></p>
</div></section>
<section><div class="wrap">
  <h2>The suites</h2>
  <div class="grid">{''.join(suite_card(s, '') for s in SUITES)}</div>
</div></section>
<section><div class="wrap">
  <h2>How a task runs</h2>
  <div class="steps">
    <div class="step"><div class="k">01 · Scene</div>{ph('Frozen simulated assembly scene and parts')}</div>
    <div class="step"><div class="k">02 · Agent</div>{ph('Coding agent controls the robot through its client / MCP tools')}</div>
    <div class="step"><div class="k">03 · Grade</div>{ph('Checker reads the end state: binary success plus per-item partial score')}</div>
    <div class="step"><div class="k">04 · Replay</div>{ph('Recorded trajectory replays to a video with the stage bar')}</div>
  </div>
</div></section>
<section><div class="wrap">
  <h2>Team</h2>
  <div class="callout">To be filled.</div>
</div></section>
"""
page("", NAME, home)

# ------------------------------------------------------------------ suites
chips = "".join(f'<button class="chip{" on" if t == "All" else ""}" data-tag="{E(t)}">{E(t)}</button>' for t in TAGS)
suites_body = f"""
<div class="wrap" style="padding-top:48px">
  <h1>Suites</h1>
  <p class="lead">{len(SUITES)} suites, grouped by where assembly happens. Each suite is a set of tasks built on one scene family.</p>
  <div class="chips">{chips}</div>
  <h2>RoboAssembly Suites <span class="muted" style="font-weight:400">{len(SUITES)}</span></h2>
  <div class="grid" id="suite-grid">{''.join(suite_card(s, '../') for s in SUITES)}</div>
</div>
<script>
document.querySelectorAll('.chip').forEach(c => c.addEventListener('click', () => {{
  document.querySelectorAll('.chip').forEach(x => x.classList.toggle('on', x === c));
  const t = c.dataset.tag;
  document.querySelectorAll('#suite-grid .card').forEach(card => {{
    card.style.display = (t === 'All' || card.dataset.tags.split('|').includes(t)) ? '' : 'none';
  }});
}}));
</script>
"""
page("suites", f"Suites · {NAME}", suites_body, "Suites")

# ------------------------------------------------------------------ suite detail
for s in SUITES:
    tasks = s.get("tasks", [])
    task_cards = "".join(f"""<div class="card"><div class="thumb">task image</div><h3>{E(t.get('title', ''))}</h3>
      <div class="meta">{E(t.get('status', ''))}</div></div>""" for t in tasks) or '<div class="callout">No tasks yet.</div>'
    body = f"""
<div class="wrap" style="padding-top:48px">
  <div class="kicker"><span class="mono-badge">{E(s['monogram'])}</span>a suite of {NAME}{' · ' + E(', '.join(s.get('robot_tags', []))) if s.get('robot_tags') else ''}</div>
  <h1>{E(s['name'])} <span class="badge orig" style="vertical-align:middle;font-size:13px">Original</span></h1>
  <p class="lead">{val(s.get('lead'), 'One-sentence description to be filled')}</p>
  <p>{val(s.get('description'), 'Longer description to be filled')}</p>
  <table class="spec">
    <tr><th>Simulator</th><td>{val(s.get('simulator'))}</td></tr>
    <tr><th>Robot</th><td>{val(s.get('robot'))}</td></tr>
    <tr><th>Tasks</th><td>{len(tasks)} tasks</td></tr>
    <tr><th>Agent time</th><td>{val(s.get('agent_time'))}</td></tr>
  </table>
</div>
<section><div class="wrap">
  <h2><span class="secnum">01</span>Results</h2>
  <div class="tabs"><span class="tab on">Overall</span><span class="tab">Standard</span><span class="tab">Privileged</span></div>
  {empty_board(3, len(tasks) or '—')}
</div></section>
<section><div class="wrap">
  <h2><span class="secnum">02</span>Tasks</h2>
  <div class="grid">{task_cards}</div>
</div></section>
"""
    page(f"suite/{s['slug']}", f"{s['name']} · {NAME}", body, "Suites")

# ------------------------------------------------------------------ simple placeholder pages
SIMPLE = {
    "leaderboard": ("Leaderboard", "Agents ranked by tasks solved, overall and per suite.",
                    '<div class="tabs"><span class="tab on">Overall</span><span class="tab">Standard</span><span class="tab">Privileged</span></div>' + empty_board(8)),
    "tasks": ("Tasks", "Every task in every suite, with its scene, goal and checker.", '<div class="callout">No tasks yet.</div>'),
    "runs": ("Runs", "Each graded agent run: score, resets used, time, and its replay video.", '<div class="callout">No runs yet.</div>'),
    "blog": ("Blog", "Notes on new suites, results and failure analyses.", '<div class="callout">No posts yet.</div>'),
    "contribute": ("Contribute", "How to add a suite or a task.", '<div class="callout">Guide to be filled.</div>'),
}
for slug, (title, lead, inner) in SIMPLE.items():
    page(slug, f"{title} · {NAME}", f'<div class="wrap" style="padding:48px 24px 24px"><h1>{title}</h1><p class="lead">{lead}</p>{inner}</div>', title)

print("built", 1 + 1 + len(SUITES) + len(SIMPLE), "pages")
