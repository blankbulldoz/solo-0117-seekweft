import {verify} from './digest.js';
import {call, el, integer, node, notice} from './common.js';
import {setup, live, publish, span} from './controls.js';
import {display, download} from './sequence.js';
let prefix, previous, cursor, last, next, busy = false, boot;
const saved = new Map();
function buttons() {
  for (const id of ['retry','download']) el(id).disabled = !last;
  for (const id of ['mark','next']) el(id).disabled = !cursor || !!last?.done;
  el('close').disabled = !cursor;
  el('open').disabled = !!cursor;
  for (const input of document.querySelectorAll('aside:first-child input')) input.disabled = !!cursor;
  el('bounds').disabled = !!cursor;
  el('markCount').textContent = `本页保存 ${saved.size} 个`;
  el('marks').replaceChildren();
  if (!saved.size) el('marks').textContent = '书签在当前进程内有效。';
  for (const [mark,m] of saved) {
    const row = node('div',`页 ${m.next} · ${mark.slice(0,5)}`);
    row.className = 'ticket';
    const resume = node('button','接读'), drop = node('button','撤销');
    resume.disabled = !!cursor;
    resume.onclick = () => run(async () => attach(await call('resume',{mark})));
    drop.onclick = () => run(async () => { await call('forget',{mark}); saved.delete(mark); notice('已撤销书签。'); });
    row.append(resume,drop);
    el('marks').append(row);
  }
}
async function refresh() {
  const data = await call('desk');
  if (!boot) setup(data);
  if (boot && boot !== data.boot) return location.reload();
  boot = data.boot;
  live(data, run);
}
async function run(action) {
  if (busy) return;
  busy = true;
  try { await action(); } catch (error) { notice(error.message,true); }
  try { await refresh(); } catch { el('live').textContent = '无法连接，请刷新'; }
  busy = false;
  buttons();
}
async function turn(repeat = false) {
  const page = await call('page',{cursor,page:repeat ? last.page : next});
  const base = repeat ? previous : prefix;
  const status = await verify(base, page);
  previous = base;
  prefix = page.chain;
  last = page; next = last.page + 1;
  display(page);
  notice(`${repeat ? '重取' : '已读'}页 ${last.page}　·　${last.rows.length} 条事件　·　${status}${last.done ? '　·　已到末页' : ''}`);
}
async function attach(data) {
  prefix = data.chain;
  cursor = data.cursor; next = data.next; last = null;
  el('start').value = data.start; el('stop').value = data.stop; el('size').value = data.size;
  for (const n of document.querySelectorAll('#lanes input')) n.checked = Object.hasOwn(data.limits,n.value);
  el('estimate').textContent = `共 ${data.total.toLocaleString('zh-CN')} 条事件`;
  display(null);
  await turn();
}
el('bounds').onclick = () => run(async () => {
  const data = await call('bounds',span());
  el('estimate').textContent = `范围内 ${data.total.toLocaleString('zh-CN')} 条事件`;
  notice('范围已核对。');
});
el('open').onclick = () => run(async () => attach(await call('open',{...span(),size:integer('size')})));
el('next').onclick = () => run(() => turn());
el('retry').onclick = () => run(() => turn(true));
el('download').onclick = () => download(last);
el('close').onclick = () => run(async () => {
  await call('close',{cursor}); cursor = last = null; display(null); notice('读口已关闭，可以重新选择范围或接读书签。');
});
el('mark').onclick = () => run(async () => {
  const data = await call('mark',{cursor}); saved.set(data.mark,data);
  notice(`已保留页 ${next} 的起点。关闭读口后可以接读。`);
});
el('tune').onclick = () => run(() => publish());
el('refresh').onclick = () => run(() => notice('已刷新现场。'));
document.querySelector('aside').oninput = () => { el('estimate').textContent = ''; };
window.addEventListener('pagehide', e => {
  if (e.persisted) return;
  const release = (action, data) => navigator.sendBeacon('/weft/' + action,new Blob([JSON.stringify(data)],{type:'application/json'}));
  if (cursor) release('close',{cursor});
  for (const mark of saved.keys()) release('forget',{mark});
});
run(() => {});
