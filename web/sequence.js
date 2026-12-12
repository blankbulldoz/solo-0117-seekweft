import {el, node} from './common.js';
const inks = ['#007666','#2865b3','#9e5619','#86489d','#b3375b','#45761d'];
export function display(page) {
  el('rail').replaceChildren();
  el('rows').replaceChildren();
  el('foot').textContent = '';
  if (!page) return;
  const body = document.createDocumentFragment();
  for (const row of page.rows) {
    const line = node('tr','');
    line.style.setProperty('--lane', inks[row[1]]);
    row.forEach((value, i) => {
      const cell = node('td', value);
      if (i === 4 && value.startsWith('写')) cell.className = 'write';
      line.append(cell);
    });
    body.append(line);
  }
  el('rows').append(body);
  el('rows').parentElement.parentElement.scrollTop = 0;
  for (const row of page.rows.slice(0, 96)) {
    const bar = node('i', '');
    bar.style.setProperty('--lane', inks[row[1]]);
    bar.title = `拍 ${row[0]} · ${row[1]} 路`;
    el('rail').append(bar);
  }
  el('rail').title = '本页前 96 条的路序';
  const reads = Object.values(page.io).reduce((n, item) => n + item.reads, 0);
  el('foot').textContent = `第 ${page.rev} 代 · 取数上限 ${page.grain} · 读取 ${reads} 次 · 累计摘要 ${page.chain}`;
}
export function download(page) {
  const a = node('a', '');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(page)], {type:'application/json'}));
  a.download = `seekweft-${page.page}-${page.sha256.slice(0,8)}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
