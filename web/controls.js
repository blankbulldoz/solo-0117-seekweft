import {el, call, node, integer, notice} from './common.js';
let revision;
export function setup(data) {
  el('trackCount').textContent = `${data.tracks.length} 路可用`;
  for (const t of data.tracks) {
    const label = node('label','');
    const check = node('input','');
    check.type = 'checkbox'; check.value = t.lane; check.checked = true;
    label.title = `${t.count} 行 · 最后拍 ${t.last}`;
    label.append(check, String(t.lane));
    el('lanes').append(label);
  }
}
export function span() {
  return {start:integer('start'), stop:integer('stop'), lanes:[...document.querySelectorAll('#lanes :checked')].map(n => +n.value)};
}
export function live(data, run) {
  const {process:p,load:m,history} = data;
  el('live').textContent = `● 在线　进程 ${p.pid}`;
  el('meter').replaceChildren();
  for (const [key,value] of Object.entries({'开放读口':data.cursors,'在途页':Object.values(m.active).reduce((a,b)=>a+b,0),'已交付行':m.rows,'轨迹取数次数':m.reads,'取回行数':m.fetched,'重取页':m.replay,'峰值内存 KiB':p.peak_kib,'系统读取次数':p.syscr ?? '不可用'})) {
    el('meter').append(node('dt', key),node('dd',value.toLocaleString('zh-CN')));
  }
  if (revision === history[0].rev) return;
  revision = history[0].rev;
  el('grain').value = history[0].grain;
  el('rev').textContent = `第 ${revision} 代`;
  el('history').replaceChildren();
  for (const r of history) {
    const line = node('div', `第 ${r.rev} 代 · ${r.grain} 行`);
    line.className = 'past';
    if (r.rev !== revision) {
      const button = node('button','复原');
      button.onclick = () => run(() => publish(r.rev));
      line.append(button);
    } else line.append(node('small','当前'));
    el('history').append(line);
  }
}
export async function publish(origin) {
  const result = origin ? await call('restore',{expected:revision,origin}) : await call('tune',{expected:revision,grain:integer('grain')});
  notice(`第 ${result.rev} 代已生效，每路一次最多取 ${result.grain} 行。`);
}
