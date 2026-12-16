const q = document.getElementById('q');
const chips = [...document.querySelectorAll('.chip')];
const groups = [...document.querySelectorAll('.grp')];
const none = document.getElementById('none');
let topic = 'all';
function apply() {
  const terms = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let shown = 0;
  for (const g of groups) {
    let n = 0;
    for (const li of g.querySelectorAll('li')) {
      const ok = (topic === 'all' || li.dataset.t === topic) && terms.every(t => li.dataset.s.includes(t));
      li.hidden = !ok;
      if (ok) n++;
    }
    g.hidden = n === 0;
    shown += n;
  }
  none.hidden = shown > 0;
}
for (const c of chips) c.addEventListener('click', () => {
  topic = c.dataset.f;
  for (const x of chips) x.classList.toggle('on', x === c);
  apply();
});
q.addEventListener('input', apply);
