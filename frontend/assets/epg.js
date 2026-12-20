/* 今日节目页：读 /epg.json（sync_epg.py 每日生成），无覆盖频道明示暂无 */
(function(){
var L=document.documentElement.lang.indexOf('en')===0?'en':(document.documentElement.lang.indexOf('zh-TW')===0?'tw':'zh');
var T={
zh:{none:'暂无节目单',now:'正在播',cov:function(c,t){return '中国频道 '+t+' 个，已覆盖 '+c+' 个（央视与主要卫视）；未覆盖的频道如实标「暂无节目单」，不拿第三方数据凑数。';},fail:'节目单数据暂时读不到，请稍后再来。',copy:'点击复制 EPG 地址',copied:'已复制 ✓'},
en:{none:'No guide yet',now:'On now',cov:function(c,t){return c+' of '+t+' China channels covered (CCTV and major satellite channels). Uncovered channels are honestly marked “No guide yet”.';},fail:'Guide data is unavailable right now.',copy:'Tap to copy EPG URL',copied:'Copied ✓'},
tw:{none:'暫無節目單',now:'正在播',cov:function(c,t){return '中國頻道 '+t+' 個，已覆蓋 '+c+' 個（央視與主要衛視）；未覆蓋的頻道如實標「暫無節目單」。';},fail:'節目單資料暫時讀不到，請稍後再來。',copy:'點擊複製 EPG 地址',copied:'已複製 ✓'}}[L];
var btn=document.getElementById('epg-copy');
if(btn)btn.addEventListener('click',function(){
  var url='https://yuan.tvbox.org/epg.xml';
  function done(){btn.textContent=T.copied;setTimeout(function(){btn.textContent=T.copy;},2000);}
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(url).then(done);
  else{var i=document.createElement('input');i.value=url;document.body.appendChild(i);i.select();document.execCommand('copy');i.remove();done();}
});
fetch('/epg.json').then(function(r){return r.json();}).then(function(d){
  document.getElementById('epg-cov').textContent=T.cov(d.covered,d.total)+'（'+d.date+'）';
  var now=Math.floor(Date.now()/1000),html='';
  d.channels.forEach(function(ch){
    html+='<section class="epg-ch"><h2>'+ch.name.replace(/</g,'&lt;')+'</h2>';
    if(!ch.programmes){html+='<p class="epg-none">'+T.none+'</p></section>';return;}
    html+='<ul class="epg-list">';
    ch.programmes.forEach(function(p){
      html+='<li><time>'+p.start+'</time><span>'+p.title.replace(/</g,'&lt;')+'</span></li>';
    });
    html+='</ul></section>';
  });
  document.getElementById('epg-grid').innerHTML=html;
}).catch(function(){document.getElementById('epg-cov').textContent=T.fail;});
})();
