#!/usr/bin/env python3
"""Extract YAML blocks only; do not repair fields or execute generated text."""
from pathlib import Path
import re

root=Path(__file__).resolve().parent
target=root/'draft.yaml'
if target.exists():
    raise SystemExit('draft.yaml exists; preserve it before extracting another response.')
text=(root/'response.txt').read_text()
blocks=re.findall(r'```(?:yaml|yml)\s*\n(.*?)```',text,re.S)
if blocks:
    text='\n---\n'.join(block.strip() for block in blocks)+'\n'
elif '```' in text:
    raise SystemExit('Unrecognised fenced reply; inspect response.txt manually.')
if not text.lstrip().startswith('apiVersion:'):
    raise SystemExit('Reply is not a plain resource document; inspect response.txt.')
target.write_text(text)
print('Saved draft.yaml. Only code fences and document boundaries changed.')
