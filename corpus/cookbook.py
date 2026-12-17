"""Build a self-contained cookbook, or use --serve for local fixture runs."""

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / 'corpus/golden-v1.jsonl'
OUTPUT = ROOT / 'target/cookbook/index.html'

PAGE = '''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Runlet cookbook</title>
<style>
:root { color-scheme:light dark; --bg:#fcfcfb; --ink:#16181d; --paper:#f1f2f0; --line:#d8dcd9; --accent:#0f7050 }
@media (prefers-color-scheme:dark) {
  :root { --bg:#0b0d10; --ink:#d8dce2; --paper:#191e24; --line:#323944; --accent:#6cd39a }
}
* { box-sizing:border-box }
body { max-width:54rem; margin:auto; padding:1rem; font:1rem/1.6 system-ui,sans-serif; color:var(--ink); background:var(--bg) }
h1,h2 { line-height:1.2; letter-spacing:-.025em }
a,summary,output { color:var(--accent) }
h2 a { color:inherit; text-decoration:none }
h2 a::before { content:'# '; color:var(--accent) }
header code { overflow-wrap:anywhere }
form { position:sticky; top:0; display:flex; gap:.5rem; padding:.75rem 0; background:var(--bg); border-bottom:1px solid var(--line) }
input,select,button { font:inherit; border:1px solid var(--line); padding:.4em .6em; background:var(--bg); color:inherit; border-radius:.25rem }
input { flex:1; min-width:0 }
select { max-width:47% }
button { background:var(--accent); color:var(--bg); margin-right:1em }
button,summary { cursor:pointer }
button:disabled { cursor:wait; opacity:.7 }
article { padding:1.8rem 0; border-bottom:1px solid var(--line); scroll-margin-top:4.5rem }
small { color:var(--accent); font-weight:600 }
h2 { margin:.4rem 0 }
p { white-space:pre-wrap; overflow-wrap:anywhere }
pre { background:var(--paper); padding:1em; overflow:auto; font-size:.9rem; line-height:1.55 }
summary { padding:.5rem 0 }
.fixture { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1rem; margin:.75rem 0 }
.fixture pre { margin:.25rem 0; white-space:pre-wrap; overflow-wrap:anywhere }
@media(max-width:36rem) { .fixture { grid-template-columns:100%; gap:0 } }
</style>
<header>
<h1>Runlet cookbook</h1>
<!--intro-->
</header>
<form role="search" onsubmit="return false">
<input type="search" aria-label="Search tasks and code" placeholder="Search tasks and code">
<select aria-label="Category"><option value="">All categories</option><!--options--></select>
</form>
<main>
<p id="empty" role="status" hidden>No matching recipes.</p>
<!--recipes-->
</main>
<script>
const search = document.querySelector('input');
const category = document.querySelector('select');
const recipes = [...document.querySelectorAll('article')];
function filter() {
  const query = search.value.toLowerCase().trim();
  for (const recipe of recipes) {
    recipe.hidden = (category.value && category.value !== recipe.dataset.category) ||
      !(recipe.id + ' ' + recipe.textContent.toLowerCase()).includes(query);
  }
  document.getElementById('empty').hidden = recipes.some(r => !r.hidden);
}
function followLink() {
  const recipe = document.getElementById(location.hash.slice(1));
  if (recipe?.hidden && recipe.matches('article')) {
    search.value = category.value = '';
    filter();
    recipe.scrollIntoView();
  }
}
search.addEventListener('input', filter);
category.addEventListener('change', filter);
window.addEventListener('hashchange', followLink);
filter();
followLink();
for (const button of document.querySelectorAll('button')) {
  button.onclick = async () => {
    const output = button.nextElementSibling;
    button.disabled = true;
    output.textContent = 'Running…';
    try {
      const id = button.closest('article').id;
      const response = await fetch('/run/' + encodeURIComponent(id), {method:'POST'});
      output.textContent = response.ok ? 'All fixtures passed.' : 'Failed. See server log.';
    } catch {
      output.textContent = 'Could not reach the local runner.';
    } finally {
      button.disabled = false;
    }
  };
}
</script>
</html>
'''


def fixture_html(fixture):
    def column(label, value):
        text = json.dumps(value, ensure_ascii=False, indent=2)
        return f'<div>{label}<pre>{escape(text)}</pre></div>'

    return ('<div class="fixture">' + column('Input', fixture['input'])
            + column('Expected output', fixture['expected']) + '</div>')


def recipe_html(task, live):
    slug = escape(task['id'])
    category = escape(task['category'])
    title = slug.replace('-', ' ').capitalize()
    fixtures = task['fixtures']
    run = '<button>Run fixtures</button><output></output>' if live else ''
    prompt, fence, code = task['prompt'].partition('```')
    source = ''
    if fence:
        snippet = code.split('\n', 1)[1].split('```', 1)[0]
        source = f'<pre><code>{escape(snippet.rstrip())}</code></pre>'
    return f'''<article id="{slug}" data-category="{category}">
<small>{category}</small>
<h2><a href="#{slug}">{title}</a></h2>
<p>{escape(prompt.strip())}</p>
{source}
<small>Runlet solution</small>
<pre><code>{escape(task['solution'].rstrip())}</code></pre>
{run}
<details><summary>{len(fixtures)} fixtures</summary>
{''.join(map(fixture_html, fixtures))}
</details>
</article>'''


def render(tasks, live=False):
    categories = sorted({task['category'] for task in tasks})
    options = ''.join(f'<option>{escape(c)}</option>' for c in categories)
    intro = f'{len(tasks)} examples with inputs and expected results.'
    if not live:
        intro += ' To run them locally, use <code>python3.12 corpus/cookbook.py --serve</code> in the Runlet repository.'
    recipes = '\n'.join(recipe_html(task, live) for task in tasks)
    return PAGE.replace('<!--intro-->', intro).replace('<!--options-->', options).replace('<!--recipes-->', recipes)


def serve(tasks, port):
    page = render(tasks, live=True).encode()
    routes = {'/run/' + task['id']: task['id'] for task in tasks}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ('/', '/index.html'):
                return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(page)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(page)

        def do_POST(self):
            if self.headers.get('Origin') != origin or self.headers.get('Host') != host:
                return self.send_error(403)
            case = routes.get(self.path)
            if not case:
                return self.send_error(404)
            try:
                subprocess.run(['cargo', 'test', '--quiet', '--locked', '--test', 'golden_corpus'],
                               cwd=ROOT, env={**os.environ, 'RUNLET_CASE': case}, timeout=120, check=True)
            except (OSError, subprocess.SubprocessError) as exc:
                self.log_error('%s', exc)
                return self.send_error(500)
            self.send_response(204)
            self.end_headers()

    with HTTPServer(('127.0.0.1', port), Handler) as server:
        host = f'127.0.0.1:{server.server_port}'
        origin = f'http://{host}'
        print(origin, flush=True)
        server.serve_forever()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve', action='store_true', help='Serve a local cookbook with fixture runs')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    tasks = [json.loads(line) for line in CORPUS.read_text(encoding='utf-8').splitlines()]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render(tasks), encoding='utf-8')
    print(OUTPUT)
    if args.serve:
        serve(tasks, args.port)
