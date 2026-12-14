"""CLI dry runs against a fake tree shaped like Chrome's (the root has no parentId)."""
import io, os, sys, contextlib, argparse, runpy
TREE = {'id': '0', 'title': '', 'children': [
    {'id': '2', 'parentId': '0', 'title': 'Other Bookmarks', 'children': [
        {'id': '3', 'parentId': '2', 'title': 'Empty', 'children': []},
        {'id': '4', 'parentId': '2', 'title': 'Personal', 'children': []}]}]}
src = open(os.path.join(os.path.dirname(__file__), '..', 'cli', 'bm')).read().split("p = argparse.ArgumentParser")[0]
ns = {}; exec(src, ns); ns['tree'] = lambda: TREE
def run(fn, **kw):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): ns[fn](argparse.Namespace(apply=False, **kw))
    return out.getvalue()
assert 'Other Bookmarks/Empty' in run('cmd_empty', delete=False)
assert 'would move folder' in run('cmd_mvdir', path='Other Bookmarks/Empty', dest='Other Bookmarks/Personal')
for bad in ('Other Bookmarks/Empty',):
    try: run('cmd_mvdir', path=bad, dest=bad); raise AssertionError('self move allowed')
    except SystemExit: pass
print('ok')
