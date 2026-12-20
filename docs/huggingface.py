"""Export the Hugging Face dataset card and its images without publishing anything."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HUB = "https://huggingface.co/datasets/EvolventAI/PrimePCB"
METADATA = """---
pretty_name: PrimePCB
license: apache-2.0
language:
  - en
tags:
  - benchmark
  - ai-agents
  - pcb-design
  - kicad
  - electronic-design-automation
  - hardware
---
"""
DOWNLOAD = """Install [Docker](https://docs.docker.com/get-docker/) with Linux containers enabled and [uv](https://docs.astral.sh/uv/getting-started/installation/). Download the task folders with the Hugging Face CLI. For a private dataset, sign in with `hf auth login` first.

```bash
uv tool install huggingface_hub
hf download EvolventAI/PrimePCB --repo-type dataset --include 'tasks/*' --local-dir PrimePCB
cd PrimePCB
```"""


def dataset_card(source):
    start = source.index("Install [Docker]")
    end = source.index("\n\n**Run the reference board**", start)
    body = source[:start] + DOWNLOAD + source[end:]
    body = body.replace('href="LICENSE"', f'href="{HUB}/blob/main/LICENSE"')
    body = body.replace(f'href="{HUB}"', f'href="{HUB}/tree/main/tasks"')
    body = body.replace("](tasks/)", f"]({HUB}/tree/main/tasks)")
    body = body.replace("](tasks/", f"]({HUB}/blob/main/tasks/")
    body = body.replace("The animated highlights illustrate the traces, not the order of the agent’s edits.", "")
    body = re.sub(r'<a id="results"[^>]*></a>|</?p(?: align="center")?>|</?details>', '', body)
    body = re.sub(r'<summary>(.*?)</summary>', r'### \1', body).replace('<strong>', '').replace('</strong>', '')
    body = body.replace('Reveal the 3D measurements', '3D measurements')
    body = re.sub(r'<picture>\s*<source [^>]*>\s*(<img [^>]*>)\s*</picture>', r'\1', body)
    body = re.sub(r'<img [^>]*src="([^"]+)"[^>]*alt="([^"]*)"[^>]*>', r'![\2](\1)', body)
    body = re.sub(r'<a href="([^"]+)">\s*(!\[.*?\]\(.*?\))\s*</a>', r'[\2](\1)', body)
    if re.search(r'</?[a-zA-Z]', body):
        raise ValueError("Unexpected HTML in the dataset card; check the source README")
    body = re.sub(r'\]\((docs/[^)]+)\.svg\)', r'](\1.png)', body)
    body = body.replace('](docs/', '](./docs/')
    body = re.sub(r'^ +(?=\[!\[)', '', body, flags=re.MULTILINE)
    body = re.sub(r'\n{3,}', '\n\n', '\n'.join(line.rstrip() for line in body.splitlines()))
    return METADATA + '\n' + body.strip() + '\n'


def export(destination):
    if destination.exists() and any(destination.iterdir()):
        raise ValueError("Choose an empty directory; do not export over a repository")
    card = dataset_card((ROOT / 'README.md').read_text(encoding='utf-8'))
    for path in re.findall(r'!\[[^\]]*\]\(\./(docs/[^)]+)\)', card):
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        source = ROOT / path
        if source.is_file():
            shutil.copyfile(source, target)
        else:
            size = []
            if source.parent.name == 'figures':
                size = ['-w', '900'] if source.name.startswith('0001-') else ['-z', '2']
            elif source.parent.name == 'icons':
                size = ['-h', '22']
            elif source.parent.name == 'badges':
                size = ['-h', '30']
            subprocess.run(['rsvg-convert', *size, '-o', target, source.with_suffix('.svg')], check=True)
    (destination / 'README.md').write_text(card, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='New or empty export directory')
    export(parser.parse_args().destination)
