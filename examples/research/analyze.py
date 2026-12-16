"""Reproducible descriptive example. Read only the bundled synthetic data."""
import csv
import hashlib
import io
import json
from decimal import Decimal
from pathlib import Path


def analyze(raw):
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    seen=set()
    values=[]
    for row in rows:
        key=row['id'].strip()
        if not key or key in seen:raise ValueError('missing or duplicate id')
        seen.add(key)
        score=row['score'].strip()
        if not score:continue
        value=Decimal(score)
        if not value.is_finite():raise ValueError('non-finite score')
        values.append(value)
    if not values:raise ValueError('no observations')
    return dict(input_sha256=hashlib.sha256(raw).hexdigest(),rows=len(rows),
                n=len(values),missing=len(rows)-len(values),zeros=values.count(0),
                mean=format(sum(values)/len(values),'.4f'))


if __name__=='__main__':
    print(json.dumps(analyze(Path(__file__).with_name('scores.csv').read_bytes()),indent=2))
