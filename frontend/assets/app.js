const L = document.documentElement.lang.startsWith('en') ? 'en' : (document.documentElement.lang.startsWith('zh-TW') ? 'tw' : 'zh');
const T = {
 zh:{channels:'个频道',checked:'最近检查',ms:'响应',ok:'可用',bad:'异常',unknown:'未检查',copy:'点击复制订阅地址',copied:'已复制 ✓',detail:'详情',empty:'没有匹配的直播源。',source:'来源与许可',health:'健康状态',format:'格式',back:'回目录',sub:'订阅地址（粘贴到 TVBox / 播放器的直播源设置）',official:'官方收录',upstream:'上游原始地址',short:'在电视的 TVBox 直播源设置里填这个短地址，代替长订阅地址',scan:'或手机扫码打开本页复制',toolbox:'整理自己的列表：m3u 工具箱',epg:'今日节目单',epgcopy:'复制 EPG 地址'},
 en:{channels:'channels',checked:'Last check',ms:'Response',ok:'Online',bad:'Error',unknown:'Not checked',copy:'Tap to copy subscription URL',copied:'Copied ✓',detail:'Details',empty:'No matching sources.',source:'Source & licence',health:'Health',format:'Format',back:'Back to directory',sub:'Subscription URL (paste into TVBox / player live-source settings)',official:'Curated',upstream:'Upstream original',short:'In TVBox live-source settings on your TV, type this short address instead of the long URL',scan:'or scan to open this page and copy',toolbox:'Tidy your own playlist: m3u toolbox',epg:"Today's TV guide",epgcopy:'Copy EPG URL'},
 tw:{channels:'個頻道',checked:'最近檢查',ms:'回應',ok:'可用',bad:'異常',unknown:'未檢查',copy:'點擊複製訂閱地址',copied:'已複製 ✓',detail:'詳情',empty:'沒有符合的直播源。',source:'來源與授權',health:'健康狀態',format:'格式',back:'回目錄',sub:'訂閱地址（貼上到 TVBox / 播放器的直播源設定）',official:'官方收錄',upstream:'上游原始地址',short:'在電視的 TVBox 直播源設定裡填這個短地址，代替長訂閱地址',scan:'或手機掃碼打開本頁複製',toolbox:'整理自己的清單：m3u 工具箱',epg:'今日節目單',epgcopy:'複製 EPG 地址'}
}[L];

/* sweep4 2026-12-20: source name/desc/category/license i18n (DB stays zh) */
const SRC_I18N = {
 en:{cn:['iptv-org China Channels','Free public channels from China, maintained by the iptv-org community and updated daily.'],
 tw:['iptv-org Taiwan, China Channels','Free public channels from Taiwan, China.'],
 hk:['iptv-org Hong Kong, China Channels','Free public channels from Hong Kong, China.'],
 zho:['iptv-org Chinese-language Channels','Free public Chinese-language channels worldwide.'],
 index:['iptv-org Global Channels','The full global set of free public channels — the most channels, best filtered to your needs.'],
 news:['iptv-org News Channels','Free public news channels worldwide.'],
 sports:['iptv-org Sports Channels','Free public sports channels worldwide.'],
 movies:['iptv-org Movie Channels','Free public movie channels worldwide.'],
 music:['iptv-org Music Channels','Free public music channels worldwide.'],
 documentary:['iptv-org Documentary Channels','Free public documentary channels worldwide.'],
 kids:['iptv-org Kids Channels','Free public kids channels worldwide.'],
 'official-news':['Official News Collection','Official public live streams from DW, France 24, NHK World, CGTN, ABC News, Al Jazeera and Arirang, curated by us. Streams are served directly by each broadcaster CDN.','Official public live streams linked directly from each broadcaster (DW expressly permits linking/embedding with attribution). We host and rebroadcast nothing; rights belong to the broadcasters.'],
 tdt:['TDTChannels Spain Channels','Curated free-to-air channels from Spain and beyond, maintained by TDTChannels; only links published by broadcasters themselves. Some channels are Spain-only.','TDTChannels open playlist (Apache-2.0); channels are public broadcasts by their broadcasters, rights belong to them.'],
 italy:['OpenIPTVItaly Italy Channels','Curated free public channels from Italy, maintained by OpenIPTVItaly; only publicly and legally accessible streams. Some channels are Italy-only.','OpenIPTVItaly open playlist (MIT); channels are public broadcasts by their broadcasters, rights belong to them.'],
 teles:['json-teles Spanish Channels','Spanish-language and international free public channels, maintained by json-teles; public access, no paid channels, official site required.','json-teles open playlist (Unlicense / public domain); channels are public broadcasts by their broadcasters, rights belong to them.']},
 tw:{cn:['iptv-org 中國頻道','中國地區免費公開頻道列表，iptv-org 社群維護，每日更新。'],
 tw:['iptv-org 中國台灣頻道','中國台灣地區免費公開頻道列表。'],
 hk:['iptv-org 中國香港頻道','中國香港地區免費公開頻道列表。'],
 zho:['iptv-org 華語頻道','全球華語免費公開頻道列表。'],
 index:['iptv-org 全球頻道','全球免費公開頻道全集，頻道數最多，適合按需篩選。'],
 news:['iptv-org 新聞頻道','全球新聞類免費公開頻道。'],
 sports:['iptv-org 體育頻道','全球體育類免費公開頻道。'],
 movies:['iptv-org 電影頻道','全球電影類免費公開頻道。'],
 music:['iptv-org 音樂頻道','全球音樂類免費公開頻道。'],
 documentary:['iptv-org 紀錄頻道','全球紀錄類免費公開頻道。'],
 kids:['iptv-org 少兒頻道','全球少兒類免費公開頻道。'],
 'official-news':['官方新聞合集','DW、France 24、NHK World、CGTN、ABC News、半島電視台、Arirang 等國際公共廣播官方公開直播流，本站精選組包，流由各機構 CDN 直供。','各廣播機構官方公開直播流直鏈（DW 明示可連結/嵌入並標註來源）；本站不託管不轉播，權利歸各機構。'],
 tdt:['TDTChannels 西班牙頻道','西班牙及國際免費地面頻道精選，TDTChannels 社群維護，只收廣播機構官網發布的連結。部分頻道限西班牙地區。','TDTChannels 開源清單（Apache-2.0）；頻道為各廣播機構公開直播，權利歸原機構。'],
 italy:['OpenIPTVItaly 義大利頻道','義大利免費公開頻道精選，OpenIPTVItaly 社群維護，只收公開合法可存取流。部分頻道限義大利地區。','OpenIPTVItaly 開源清單（MIT）；頻道為各廣播機構公開直播，權利歸原機構。'],
 teles:['json-teles 西語頻道','西班牙語及國際免費公開頻道，json-teles 社群維護，要求公開可存取、無付費、帶官網連結。','json-teles 開源清單（Unlicense / public domain）；頻道為各廣播機構公開直播，權利歸原機構。']}
};
const CAT_I18N = {
 en:{'地区':'Region','全球':'Global','新闻':'News','体育':'Sports','电影':'Movies','音乐':'Music','纪录':'Documentary','少儿':'Kids'},
 tw:{'地区':'地區','全球':'全球','新闻':'新聞','体育':'體育','电影':'電影','音乐':'音樂','纪录':'紀錄','少儿':'少兒'}
};
const LIC_I18N = {
 en:'iptv-org open-source collection (Unlicense / public domain); channels are public broadcasts by their respective broadcasters, rights belong to them.',
 tw:'iptv-org 開源合集（Unlicense / public domain）；頻道為各廣播機構公開直播，權利歸原機構。'
};
const SHORT={cn:'2001',tw:'2002',hk:'2003',zho:'2004',index:'2005',news:'2006',sports:'2007',movies:'2008',music:'2009',documentary:'2010',kids:'2011','official-news':'2013',tdt:'2014',italy:'2015',teles:'2016'};
function slugOf(x){return ((x.source_url||x.upstream_url||'').split('/').pop()||'').replace(/\.m3u8?$/,'');}
function shortBlock(x){const c=SHORT[slugOf(x)];if(!c)return '';
  return `<div class="shortrow"><img class="qr" src="https://www.tvbox.org/assets/qr/${c}.svg" alt="QR ${c}" width="72" height="72" loading="lazy"><span>${T.short}<br><strong>tvbox.org/go/${c}</strong><br>${T.scan}</span></div>`;}
function loc(x){
  if(L==='zh') return x;
  const slug=slugOf(x);
  const t=(SRC_I18N[L]||{})[slug];
  return {...x, title:t?t[0]:x.title, description:t?t[1]:x.description,
    category:(CAT_I18N[L]||{})[x.category]||x.category,
    license:t&&t[2]?t[2]:(x.license&&x.license.includes('iptv-org')?LIC_I18N[L]:x.license)};
}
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
  const items = (d.items || []).sort((a,b)=>a.id-b.id).map(loc);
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
      ${shortBlock(x)}
      <div class="actions" style="margin:0"><button class="btn copybtn" onclick="copyUrl(this,'${esc(x.source_url)}')">${T.copy}</button>
      <a class="btn ghost" href="source.html?id=${x.id}">${T.detail}</a></div></article>`).join('')
      : `<p class="note">${T.empty}</p>`;
  };
  if(fbox){ fbox.innerHTML = `<button class="on" data-c="">${L==='en'?'All':'全部'}</button>`+cats.map(c=>`<button data-c="${esc(c)}">${esc(c)}</button>`).join('');
    fbox.onclick=e=>{ if(e.target.tagName!=='BUTTON')return; fbox.querySelectorAll('button').forEach(b=>b.classList.remove('on')); e.target.classList.add('on'); render(document.getElementById('q').value.trim().toLowerCase(), e.target.dataset.c); }; }
  document.getElementById('q').oninput=e=>render(e.target.value.trim().toLowerCase(), fbox?.querySelector('.on')?.dataset.c||'');
  render();
}
async function loadDetail(){
  const box = document.getElementById('detail'); if(!box) return;
  const id = new URLSearchParams(location.search).get('id');
  const r = await fetch('/api/sources/'+id);
  if(!r.ok){ box.innerHTML = `<p class="note">404</p>`; return; }
  if(!document.querySelector('script[src*="adsbygoogle.js"]')){var _ad=document.createElement('script');_ad.async=true;_ad.crossOrigin='anonymous';_ad.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9530054508496910';document.head.appendChild(_ad);}
  const x = loc(await r.json());
  document.title = x.title + ' | ' + document.title;
  box.innerHTML = `<p class="crumb"><a href="./">${T.back}</a> / ${esc(x.category||'')}</p>
    <h1>${esc(x.title)}</h1><p>${esc(x.description||'')}</p>
    <div class="meta"><span class="tag">${esc(x.category||'')}</span>${x.channel_count!=null?`<span>${x.channel_count} ${T.channels}</span>`:''}<span>${T.format} ${esc(x.source_type||'m3u')}</span></div>
    <h2>${T.sub}</h2><div class="sub" title="${T.copy}" style="cursor:pointer" onclick="copyUrl(this.querySelector('span')||this,'${esc(x.source_url)}')"><span>${esc(x.source_url)}</span></div>
    <div class="actions"><button class="btn" onclick="copyUrl(this,'${esc(x.source_url)}')">${T.copy}</button>
    ${x.homepage?`<a class="btn ghost" href="${esc(x.homepage)}" rel="noopener">${T.source}</a>`:''}</div>
    ${shortBlock(x)}
    <p class="note"><a href="epg.html">${T.epg}</a> · <a href="#" onclick="copyUrl(this,'https://yuan.tvbox.org/epg.xml');return false">${T.epgcopy}</a> · tvbox.org/go/2012</p>
    <p class="note"><a href="https://www.tvbox.org/toolbox/${L==='zh'?'':L+'/'}">${T.toolbox}</a></p>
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
