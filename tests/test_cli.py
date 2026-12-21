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

# bm rm: dry run lists matches, never folders, refuses empty match, scopes by folder, removes only by id when applied
TREE['children'][0]['children'] += [
    {'id': '5', 'parentId': '2', 'title': 'Keep me', 'url': 'https://a.example/keep'},
    {'id': '7', 'parentId': '2', 'title': 'Old event', 'url': 'https://c.example/old'}]
TREE['children'][0]['children'][1]['children'] = [{'id': '6', 'parentId': '4', 'title': 'Old event', 'url': 'https://b.example/old'}]
def rm(**kw):
    out = io.StringIO(); kw = dict(dict(match=None, id=None, folder=None, delete=False, apply=False), **kw)
    with contextlib.redirect_stdout(out): ns['cmd_rm'](argparse.Namespace(**kw))
    return out.getvalue()
o = rm(match='old event'); assert o.count('would delete') == 2 and 'dry run' in o, o
o = rm(match='old event', folder='Other Bookmarks/Personal'); assert o.count('would delete') == 1 and 'id=6' in o, o
o = rm(match='Empty'); assert '0 bookmark' in o, o   # folder title never matches
for bad in (dict(), dict(match='  '), dict(id=['999'])):
    try: rm(**bad); raise AssertionError(f'accepted {bad}')
    except SystemExit: pass
calls = []; ns['call'] = lambda op, **k: calls.append((op, k)); ns['backup'] = lambda: None
rm(match='old event', apply=True); assert not calls, 'apply without --delete must not remove'
rm(id=['7'], apply=True, delete=True); assert calls == [('remove', {'id': '7'})], calls
print('rm ok')
