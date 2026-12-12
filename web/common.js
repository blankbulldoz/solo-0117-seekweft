export const el = id => document.getElementById(id);
export function node(tag, text) {
  const n = document.createElement(tag);
  n.textContent = text;
  return n;
}
export function notice(text, error = false) {
  el('notice').classList.toggle('error', error);
  el('notice').textContent = text;
}
export async function call(action, data) {
  const options = data ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)} : {};
  let response;
  try { response = await fetch('/weft/' + action, options); }
  catch { throw new Error('无法连接服务，请核对进程。'); }
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}
export const integer = id => el(id).valueAsNumber;
