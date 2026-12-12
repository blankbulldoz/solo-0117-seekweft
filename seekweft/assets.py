from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'web'
TYPES = {'.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript'}


def files():
    return {('/' if p.name == 'index.html' else '/' + p.name): (TYPES[p.suffix], p.read_bytes())
            for p in ROOT.iterdir() if p.suffix in TYPES and p.is_file()}
