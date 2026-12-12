// 使用实际收到的事件与上一次进度独立核对页回执。
function bytes(hex) {
  if (!/^[0-9a-f]{64}$/.test(hex)) throw new Error('收到的摘要格式不正确');
  return Uint8Array.from(hex.match(/../g), pair => parseInt(pair, 16));
}
function hex(buffer) {
  return [...new Uint8Array(buffer)].map(n => n.toString(16).padStart(2, '0')).join('');
}
export async function verify(prefix, page) {
  if (!crypto.subtle) return '当前环境无法核对摘要';
  const data = new TextEncoder().encode(JSON.stringify(page.rows));
  const digest = await crypto.subtle.digest('SHA-256', data);
  const join = new Uint8Array(64);
  join.set(bytes(prefix));
  join.set(new Uint8Array(digest), 32);
  const chain = await crypto.subtle.digest('SHA-256', join);
  if (hex(digest) !== page.sha256 || hex(chain) !== page.chain) {
    throw new Error('页回执与本地摘要不符，请重试或核对介质。');
  }
  return '摘要相符';
}
