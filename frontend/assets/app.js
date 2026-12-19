const L = document.documentElement.lang.startsWith('en') ? 'en' : (document.documentElement.lang.startsWith('zh-TW') ? 'tw' : 'zh');
const T = {
 zh:{channels:'个频道',checked:'最近检查',ms:'响应',ok:'可用',bad:'异常',unknown:'未检查',copy:'点击复制订阅地址',copied:'已复制 ✓',detail:'详情',empty:'没有匹配的直播源。',source:'来源与许可',health:'健康状态',format:'格式',back:'回目录',sub:'订阅地址（粘贴到 TVBox / 播放器的直播源设置）',official:'官方收录',upstream:'上游原始地址'},
 en:{channels:'channels',checked:'Last check',ms:'Response',ok:'Online',bad:'Error',unknown:'Not checked',copy:'Tap to copy subscription URL',copied:'Copied ✓',detail:'Details',empty:'No matching sources.',source:'Source & licence',health:'Health',format:'Format',back:'Back to directory',sub:'Subscription URL (paste into TVBox / player live-source settings)',official:'Curated',upstream:'Upstream original'},
 tw:{channels:'個頻道',checked:'最近檢查',ms:'回應',ok:'可用',bad:'異常',unknown:'未檢查',copy:'點擊複製訂閱地址',copied:'已複製 ✓',detail:'詳情',empty:'沒有符合的直播源。',source:'來源與授權',health:'健康狀態',format:'格式',back:'回目錄',sub:'訂閱地址（貼上到 TVBox / 播放器的直播源設定）',official:'官方收錄',upstream:'上游原始地址'}
}[L];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function health(s){
  if(!s.last_check_at) return `<span>${T.unknown}</span>`;
  const ok = !s.last_error;
  return `<span class="${ok?'ok':'bad'}">${ok?T.ok:T.bad}</span><span>${T.checked} ${esc(String(s.last_check_at).slice(0,16).replace('T',' '))}</span>` +
    (s.last_response_ms!=null?`<span>${T.ms} ${s.last_response_ms}ms</span>`:'');
}
async function loadList(){
  const grid = document.getElementById('grid'); if(!grid) return;
  const r = await fetch('/api/sources?page_size=100'); const d = await r.json();
  const items = (d.items || []).sort((a,b)=>a.id-b.id);
  const cats = [...new Set(items.map(x=>x.category).filter(Boolean))];
  const fbox = document.getElementById('filters');
  const render = (q='',cat='')=>{
    const list = items.filter(x=>(!cat||x.category===cat)&&(!q||(x.title+x.description).toLowerCase().includes(q)));
    grid.innerHTML = list.length ? list.map(x=>`
      <article class="card copycard" data-copy="${esc(x.source_url)}" title="${T.copy}"><h2><a href="source.html?id=${x.id}">${esc(x.title)}</a></h2>
      <p>${esc(x.description||'')}</p>
      <div class="meta"><span class="tag">${esc(x.category||'')}</span>${x.is_official?`<span class="tag">${T.official}</span>`:''}
      ${x.channel_count!=null?`<span>${x.channel_count} ${T.channels}</span>`:''}</div>
      <div class="meta">${health(x)}</div>
      <div class="actions" style="margin:0"><button class="btn copybtn" onclick="copyUrl(this,'${esc(x.source_url)}')">${T.copy}</button>
      <a class="btn ghost" href="source.html?id=${x.id}">${T.detail}</a></div></article>`).join('')
      : `<p class="note">${T.empty}</p>`;
  };
  if(fbox){ fbox.innerHTML = `<button class="on" data-c="">All</button>`+cats.map(c=>`<button data-c="${esc(c)}">${esc(c)}</button>`).join('');
    fbox.onclick=e=>{ if(e.target.tagName!=='BUTTON')return; fbox.querySelectorAll('button').forEach(b=>b.classList.remove('on')); e.target.classList.add('on'); render(document.getElementById('q').value.trim().toLowerCase(), e.target.dataset.c); }; }
  document.getElementById('q').oninput=e=>render(e.target.value.trim().toLowerCase(), fbox?.querySelector('.on')?.dataset.c||'');
  render();
}
async function loadDetail(){
  const box = document.getElementById('detail'); if(!box) return;
  const id = new URLSearchParams(location.search).get('id');
  const r = await fetch('/api/sources/'+id);
  if(!r.ok){ box.innerHTML = `<p class="note">404</p>`; return; }
  const x = await r.json();
  document.title = x.title + ' | ' + document.title;
  box.innerHTML = `<p class="crumb"><a href="./">${T.back}</a> / ${esc(x.category||'')}</p>
    <h1>${esc(x.title)}</h1><p>${esc(x.description||'')}</p>
    <div class="meta"><span class="tag">${esc(x.category||'')}</span>${x.channel_count!=null?`<span>${x.channel_count} ${T.channels}</span>`:''}<span>${T.format} ${esc(x.source_type||'m3u')}</span></div>
    <h2>${T.sub}</h2><div class="sub" title="${T.copy}" style="cursor:pointer" onclick="copyUrl(this.querySelector('span')||this,'${esc(x.source_url)}')"><span>${esc(x.source_url)}</span></div>
    <div class="actions"><button class="btn" onclick="copyUrl(this,'${esc(x.source_url)}')">${T.copy}</button>
    ${x.homepage?`<a class="btn ghost" href="${esc(x.homepage)}" rel="noopener">${T.source}</a>`:''}</div>
    <h2>${T.health}</h2><div class="meta">${health(x)}</div>
    ${x.last_error?`<p class="note">${esc(x.last_error)}</p>`:''}
    <h2>${T.source}</h2><p class="note">${esc(x.license||'')}</p>
    ${x.upstream_url?`<p class="note">${T.upstream}：<a href="${esc(x.upstream_url)}" rel="noopener">${esc(x.upstream_url)}</a></p>`:''}`;
}
window.copyUrl = async (btn,url)=>{
  const done=()=>{ const o=btn.textContent; btn.textContent=T.copied; setTimeout(()=>btn.textContent=o,2000); };
  try{ await navigator.clipboard.writeText(url); done(); }
  catch(e){ const ta=document.createElement('textarea'); ta.value=url; ta.style.position='fixed'; ta.style.opacity='0';
    document.body.appendChild(ta); ta.select();
    const ok=document.execCommand&&document.execCommand('copy'); ta.remove();
    if(ok) done(); else prompt(T.copy,url); }
};
document.addEventListener('click',e=>{
  const card=e.target.closest('.copycard'); if(!card) return;
  if(e.target.closest('a,button')) return;
  copyUrl(card.querySelector('.copybtn'), card.dataset.copy);
});
loadList(); loadDetail();
