#!/usr/bin/env python3
"""Ask local Ollama; preserve request and complete response before inspection."""
import json
from pathlib import Path
import time
import urllib.request

root=Path(__file__).resolve().parent
outputs=['request.json','response.json','response.txt']
if any((root/name).exists() for name in outputs):
    raise SystemExit('Keep previous responses; use a fresh copy of the lab folder.')
body=dict(model='qwen3:0.6b',prompt=(root/'prompt.txt').read_text(),
          think=False,stream=False,options=dict(seed=42,temperature=0,num_ctx=4096,num_predict=1500))
(root/'request.json').write_text(json.dumps(body,indent=2)+'\n')
print('Asking local Ollama. Waiting for complete response...',flush=True)
request=urllib.request.Request('http://127.0.0.1:11434/api/generate',
    data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
started=time.monotonic()
with urllib.request.urlopen(request,timeout=240) as reply:
    response=json.load(reply)
(root/'response.json').write_text(json.dumps(response,indent=2)+'\n')
(root/'response.txt').write_text(response['response'])
print(f'Saved response.json and response.txt after {time.monotonic()-started:.1f}s.')
if not response.get('done') or response.get('done_reason')=='length':
    raise SystemExit('Partial response saved. Inspect it before continuing.')
