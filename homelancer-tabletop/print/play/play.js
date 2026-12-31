// Print Play: every card set in sets.js, made by tools/print/make.py. Tap cards to pick them, then print only those, one to a 4 x 6 page.
(() => {
'use strict';
const $ = s => document.querySelector(s), V = '?v=1.06', ORDER = ['Rules', 'Players', 'Boarding', 'Maps', 'Campaign'], S = [...window.PRINTPLAY].sort((a, b) => ORDER.indexOf(a.g) - ORDER.indexOf(b.g)), KEY = 'hltt-print', pl = n => n + (n === 1 ? ' card' : ' cards'), on = new Set(); try { for (const k of JSON.parse(localStorage.getItem(KEY) || '[]')) on.add(k); } catch (e) { /* private window */ }
const all = S.flatMap(s => s.c.map((n, i) => ({ id: s.k + '-' + (i + 1), n, s }))), ids = new Set(all.map(c => c.id)); for (const k of on) if (!ids.has(k)) on.delete(k);
$('#jump').innerHTML = S.map(s => '<a href="#' + s.k + '">' + s.n + '</a>').join('');
$('#sets').innerHTML = S.map(s => '<section class="set" id="' + s.k + '"><header><h2>' + s.n + '<span>' + pl(s.c.length) + (s.per ? ' for each ' + s.per : '') + '</span></h2><button class="b" data-set="' + s.k + '"></button><p>' + s.t + ' <a href="' + s.k + '.pdf' + V + '" style="color:var(--cy)">Open as a PDF</a></p></header><div class="row">' + s.c.map((n, i) => '<button class="card" data-c="' + s.k + '-' + (i + 1) + '"><img loading="lazy" width="1800" height="1200" alt="" src="' + s.k + '-' + (i + 1) + '.webp' + V + '"><small><span>' + n + '</span><b></b></small></button>').join('') + '</div></section>').join('');
function draw() {
  document.querySelectorAll('.card').forEach(b => { const y = on.has(b.dataset.c); b.classList.toggle('on', y); b.querySelector('b').textContent = y ? 'Picked' : ''; }); document.querySelectorAll('[data-set]').forEach(b => { const L = all.filter(c => c.s.k === b.dataset.set), y = L.every(c => on.has(c.id)); b.setAttribute('aria-pressed', y); b.textContent = y ? 'Picked' : 'Pick all'; });
  $('#bar').hidden = !on.size; $('#n').textContent = pl(on.size) + ' picked'; $('#go').textContent = 'Print ' + pl(on.size); try { localStorage.setItem(KEY, JSON.stringify([...on])); } catch (e) { /* private window */ }
}
// enough for a first game: the rules, two players, one star system, one Imperium frigate and its crew
const FIRST = c => ['battle', 'flying', 'status', 'missions', 'markers', 'tiles', 'gear'].includes(c.s.k) || /^Imperium Frigate/.test(c.n) || c.s.k === 'systems' && /Solara/.test(c.n) || c.s.k === 'enemies' && /^(Sergeant|Officer|Zealot|Warlord|Imperium Mech|Captain)/.test(c.n);
{ const L = all.filter(FIRST), b = $('#first'); b.textContent = 'Pick a first game, ' + pl(L.length); b.onclick = () => { on.clear(); for (const c of L) on.add(c.id); draw(); }; $('#total').textContent = 'The whole game is ' + pl(all.length) + '. You don’t need them all at once.'; }
let at = 0; const big = $('#big'), show = i => { at = (i + all.length) % all.length; const c = all[at]; big.querySelector('img').src = c.id + '.webp' + V; big.querySelector('img').alt = c.n; $('#pick').textContent = on.has(c.id) ? 'Take it out' : 'Pick this card'; if (!big.open) big.showModal(); };
const flip = k => { on.has(k) ? on.delete(k) : on.add(k); draw(); };
$('#sets').onclick = e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.set) { const L = all.filter(c => c.s.k === b.dataset.set), y = L.every(c => on.has(c.id)); for (const c of L) y ? on.delete(c.id) : on.add(c.id); draw(); } else show(all.findIndex(c => c.id === b.dataset.c)); };
big.onclick = e => { const b = e.target.closest('button'); if (!b) { if (e.target === big) big.close(); return; } if (b.dataset.d) show(at + +b.dataset.d); else if (b.id === 'pick') { flip(all[at].id); show(at); } else big.close(); };
$('#clear').onclick = () => { on.clear(); draw(); };
$('#go').onclick = async () => { const b = $('#go'), L = all.filter(c => on.has(c.id)); b.disabled = true; b.textContent = 'Getting the cards ready'; $('#paper').innerHTML = L.map(c => '<img alt="" src="' + c.id + '.webp' + V + '">').join(''); await Promise.all([...$('#paper').children].map(i => i.decode().catch(() => {}))); b.disabled = false; draw(); window.print(); };
draw();
})();
