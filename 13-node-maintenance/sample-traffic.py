#!/usr/bin/env python3
"""Sample the fixed local NodePort identity endpoint for maintenance evidence."""
import argparse
import json
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--seconds', type=float, default=30, help='Bounded sampling duration')
parser.add_argument('--interval', type=float, default=.5, help='Seconds between requests')
parser.add_argument('--timeout', type=float, default=2, help='Per-request timeout in seconds')
parser.add_argument('--label', default='sample')
parser.add_argument('--summary-json', type=Path)
args = parser.parse_args()
if not 0 < args.seconds <= 120 or not 0 < args.interval <= 10 or not 0 < args.timeout <= 10:
    parser.error('seconds must be 0-120; interval and timeout must be 0-10')
url = 'http://127.0.0.1:18090/identity'
started = time.time()
deadline = time.monotonic() + args.seconds
records = []
while time.monotonic() < deadline:
    began = time.time()
    record = {'label': args.label, 'unix': began, 'url': url}
    try:
        with urllib.request.urlopen(url, timeout=args.timeout) as response:
            body = response.read().decode()
            record['status'] = response.status
            identity = json.loads(body)
            record.update(pod=identity.get('pod'), node=identity.get('node'))
    except urllib.error.HTTPError as error:
        record.update(status=error.code, error=error.read().decode(errors='replace'))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        record.update(status=None, error=repr(error))
    records.append(record)
    print(json.dumps(record, sort_keys=True), flush=True)
    remaining = deadline - time.monotonic()
    if remaining > 0:
        time.sleep(min(args.interval, remaining))
summary = {
    'label': args.label,
    'url': url,
    'started_unix': started,
    'finished_unix': time.time(),
    'duration_seconds': args.seconds,
    'requests': len(records),
    'status_counts': dict(Counter(str(row.get('status')) for row in records)),
    'errors': [row for row in records if row.get('status') != 200],
    'pods': sorted({row['pod'] for row in records if row.get('pod')}),
    'nodes': sorted({row['node'] for row in records if row.get('node')}),
    'note': 'Observed bounded HTTP results; samples do not guarantee zero downtime.'
}
if args.summary_json:
    args.summary_json.write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps({'summary': summary}, sort_keys=True), flush=True)
