import argparse
from studio.data import load
from studio.config import DATA
from studio.store import index_items
import json

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sample',action='store_true');p.add_argument('--reset-docs',action='store_true');a=p.parse_args()
    if a.reset_docs:
        from studio.store import collections
        col=collections()[1]
        ids=col.get()['ids']
        if ids:col.delete(ids=ids)
    items=json.loads((DATA/'sample.json').read_text(encoding='utf-8')) if a.sample else load()
    print(index_items(items))
