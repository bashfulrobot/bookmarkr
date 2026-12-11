"""Protocol test: fake the extension over the host's stdio and drive it via the unix socket."""
import json, os, socket, struct, subprocess, sys, tempfile, time
home = tempfile.mkdtemp(); env = dict(os.environ, HOME=home)
host = os.path.join(os.path.dirname(__file__), '..', 'host', 'bookmarkr-host')
h = subprocess.Popen([sys.executable, host], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env)
sock = os.path.join(home, '.local/state/bookmarkr/sock')
for _ in range(50):
    if os.path.exists(sock): break
    time.sleep(0.1)
assert oct(os.stat(sock).st_mode & 0o777) == '0o600'
s = socket.socket(socket.AF_UNIX); s.connect(sock)
s.sendall(b'{"op":"ping","args":{}}\n')
n = struct.unpack('<I', h.stdout.read(4))[0]; req = json.loads(h.stdout.read(n))
assert req['op'] == 'ping', req
b = json.dumps({'id': req['id'], 'ok': True, 'result': 'pong'}).encode()
h.stdin.write(struct.pack('<I', len(b)) + b); h.stdin.flush()
assert json.loads(s.makefile('r').readline())['result'] == 'pong'
h.terminate(); print('ok')
