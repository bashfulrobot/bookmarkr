// bookmarkr: relays JSON ops from the bm CLI (via native host) to chrome.bookmarks.
const HOST = 'com.bashfulrobot.bookmarkr';
let port = null;

const slim = (n) => ({ id: n.id, parentId: n.parentId, index: n.index, title: n.title, url: n.url, children: n.children && n.children.map(slim) });

const OPS = {
  ping: async () => 'pong',
  tree: async () => (await chrome.bookmarks.getTree()).map(slim),
  search: async ({ query }) => (await chrome.bookmarks.search(query)).map(slim),
  create: async ({ parentId, title, url, index }) => slim(await chrome.bookmarks.create({ parentId, title, url, index })),
  move: async ({ id, parentId, index }) => slim(await chrome.bookmarks.move(id, { parentId, index })),
  update: async ({ id, title, url }) => slim(await chrome.bookmarks.update(id, { title, url })),
  // Non-recursive only: Chrome refuses non-empty folders. removeTree is deliberately not exposed.
  remove: async ({ id }) => { await chrome.bookmarks.remove(id); return 'removed'; },
};

function connect() {
  port = chrome.runtime.connectNative(HOST);
  port.onMessage.addListener(async (msg) => {
    const op = Object.prototype.hasOwnProperty.call(OPS, msg.op) ? OPS[msg.op] : null;
    try {
      if (!op) throw new Error('unknown op ' + msg.op);
      port.postMessage({ id: msg.id, ok: true, result: await op(msg.args || {}) });
    } catch (e) {
      port.postMessage({ id: msg.id, ok: false, error: String(e && e.message || e) });
    }
  });
  port.onDisconnect.addListener(() => { port = null; setTimeout(connect, 5000); });
}
connect();
chrome.runtime.onStartup.addListener(() => { if (!port) connect(); });
chrome.runtime.onInstalled.addListener(() => { if (!port) connect(); });
