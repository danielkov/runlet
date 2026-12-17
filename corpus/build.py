"""Build the checked-in JSONL and the two Hugging Face dataset configurations."""
import argparse
import json
from pathlib import Path
import re
import shutil
import tomllib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VERSION = tomllib.loads((ROOT / 'Cargo.toml').read_text())['package']['version']


def records():
    seen = set()
    for folder in sorted((HERE / 'tasks').glob('*/*')):
        if not folder.is_dir():
            continue
        slug = folder.name
        if not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', slug) or slug in seen:
            raise ValueError(f'Invalid or duplicate task ID: {slug}')
        seen.add(slug)
        yield {
            'id': slug,
            'category': folder.parent.name,
            'prompt': (folder / 'task.md').read_text(encoding='utf8').strip(),
            'solution': (folder / 'solution.rnlt').read_text(encoding='utf8'),
            'fixtures': json.loads((folder / 'fixtures.json').read_text(encoding='utf8')),
        }
    if not seen:
        raise ValueError('No tasks found')


def jsonl(rows):
    return ''.join(json.dumps(row, ensure_ascii=False, allow_nan=False) + '\n' for row in rows)


def build(check):
    tasks = list(records())
    golden = HERE / 'golden-v1.jsonl'
    data = jsonl(tasks)
    if check:
        if golden.read_bytes() != data.encode():
            raise SystemExit('Stale golden-v1.jsonl: run python3.12 corpus/build.py')
    else:
        golden.write_bytes(data.encode())

    hub = ROOT / 'target' / 'huggingface'
    hub.mkdir(exist_ok=True, parents=True)
    # Arrow columns need a consistent type even when fixture inputs vary by task.
    pairs, sources = [], []
    for task in tasks:
        metadata = dict(id=task['id'], category=task['category'], language='runlet', version=VERSION)
        pairs.append(dict(**metadata, prompt=task['prompt'], solution=task['solution'],
                          fixtures_json=json.dumps(task['fixtures'], ensure_ascii=False)))
        sources.append(dict(**metadata, text=task['solution']))
    (hub / 'instruction.jsonl').write_bytes(jsonl(pairs).encode())
    (hub / 'source.jsonl').write_bytes(jsonl(sources).encode())
    shutil.copyfile(ROOT / 'LICENSE-MIT', hub / 'LICENSE')
    count = sum(len(task['fixtures']) for task in tasks)
    card = (HERE / 'dataset-card.md').read_text(encoding='utf8')
    (hub / 'README.md').write_text(card.replace('@VERSION@', VERSION).replace('@TASKS@', str(len(tasks)))
                                  .replace('@FIXTURES@', str(count)), encoding='utf8')
    print(f'Runlet {VERSION}: {len(tasks)} tasks, {count} fixtures')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail instead of rewriting stale JSONL')
    build(parser.parse_args().check)
