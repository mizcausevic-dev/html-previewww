const $=id=>document.getElementById(id), $$=s=>document.querySelectorAll(s);
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n};
let all=new Map(),pages=[],shown=[],folder='',idx=0,vw=1280,pw=0,io;
/* refuse to run inside another site's frame */
if(top!==self){document.body.textContent='Open HTML Previewww in its own tab.';throw new Error('framed')}
/* Browser storage is shared by every page on the same origin: all of a user's github.io sites,
   and all local files. So nothing is saved on github.io, and saving is opt-in elsewhere. */
const canSave=!/(^|\.)github\.io$/i.test(location.hostname);
let saving=false;try{saving=canSave&&localStorage.getItem('previewww-remember')==='1'}catch{}
const forget=()=>{try{localStorage.removeItem('previewww-favs');localStorage.removeItem('previewww-remember');indexedDB.deleteDatabase('previewww')}catch{}};
if(!saving)forget();
let favs=new Set();if(saving)try{favs=new Set(JSON.parse(localStorage.getItem('previewww-favs')||'[]'))}catch{}
const saveFavs=()=>{if(saving)try{localStorage.setItem('previewww-favs',JSON.stringify([...favs]))}catch{}};
const size=b=>b<1024?b+' B':b<1048576?(b/1024).toFixed(1)+' KB':(b/1048576).toFixed(1)+' MB';
const when=t=>new Date(t).toLocaleDateString(undefined,{day:'numeric',month:'short',year:'numeric'});

function join(base,ref){
 if(!ref||/^([a-z][a-z0-9+.-]*:|\/\/|#)/i.test(ref))return null;
 const out=ref.startsWith('/')?[base.split('/')[0]]:base.split('/').slice(0,-1);
 let clean=ref.split(/[?#]/)[0];try{clean=decodeURIComponent(clean)}catch{}
 for(const s of clean.split('/')){if(s==='..')out.pop();else if(s&&s!=='.')out.push(s)}
 return out.join('/');
}
/* only web file types may be inlined, so a page cannot pull in documents or data files */
const KIND={css:/\.css$/i,js:/\.m?js$/i,font:/\.(woff2?|ttf|otf)$/i,img:/\.(png|jpe?g|gif|webp|avif|svg|ico|bmp)$/i,media:/\.(mp4|webm|ogv|mp3|m4a|wav|ogg)$/i};
const asset=(base,ref,...kinds)=>{const f=all.get(join(base,ref));return f&&kinds.some(k=>KIND[k].test(f.name))&&f.size<(KIND.media.test(f.name)?25e6:5e6)?f:null};
const dataUrl=f=>new Promise(r=>{const x=new FileReader;x.onload=()=>r(x.result);x.onerror=()=>r('');x.readAsDataURL(f)});
/* linear-time pattern, and every use of a file counts against the budget */
async function css(text,base,take){
 const re=/url\(\s*(?:"([^"\n]*)"|'([^'\n]*)'|([^\s"'()]+))\s*\)/g,seen=new Map();let out='',at=0;
 for(const m of text.matchAll(re)){
  const f=take(base,m[1]??m[2]??m[3],'img','font');if(!f)continue;
  if(!seen.has(f))seen.set(f,await dataUrl(f));
  out+=text.slice(at,m.index)+'url("'+seen.get(f)+'")';at=m.index+m[0].length;
 }
 return out+text.slice(at);
}
/* Every script that may run starts with GUARD, and the page policy lists only those exact scripts by hash.
   A nested frame inherits that policy, so no code can run anywhere in the preview with WebRTC, which CSP cannot block.
   The sloppy-mode "this" is the global object and cannot be shadowed by page code. */
const GUARD='(function(){delete this.RTCPeerConnection;delete this.webkitRTCPeerConnection;delete this.mozRTCPeerConnection})();';
const sha=async t=>{const b=new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t)));return"'sha256-"+btoa(String.fromCharCode(...b))+"'"};
const HINTS='link:is([rel~="dns-prefetch" i],[rel~="preconnect" i],[rel~="prefetch" i],[rel~="preload" i],[rel~="modulepreload" i],[rel~="prerender" i],[rel~="manifest" i])';
/* Parse inertly, then inline files that live in the chosen folder. */
async function build(p,budget){
 const take=(base,ref,...kinds)=>{const f=asset(base,ref,...kinds);if(!f||f.size>budget)return null;budget-=f.size;return f};
 const run=$('js').checked,hashes=[];
 const d=new DOMParser().parseFromString(await p.file.text(),'text/html');
 async function clean(root){
  root.querySelectorAll('meta[http-equiv="refresh" i],meta[http-equiv="x-dns-prefetch-control" i],'+HINTS).forEach(n=>n.remove());
  root.querySelectorAll('iframe,frame').forEach(n=>{n.removeAttribute('src');n.removeAttribute('srcdoc')});
  for(const n of root.querySelectorAll('link[rel~="stylesheet" i][href]')){
   const f=take(p.path,n.getAttribute('href'),'css');if(!f)continue;
   const s=d.createElement('style');s.textContent=await css(await f.text(),join(p.path,n.getAttribute('href')),take);n.replaceWith(s);
  }
  for(const n of root.querySelectorAll('style'))n.textContent=await css(n.textContent,p.path,take);
  for(const n of root.querySelectorAll('[style*="url("]'))n.setAttribute('style',await css(n.getAttribute('style'),p.path,take));
  for(const n of root.querySelectorAll('img[src],source[src],video[src],audio[src],video[poster]'))for(const a of ['src','poster']){
   if(!n.hasAttribute(a))continue;const f=take(p.path,n.getAttribute(a),'img','media');if(f)n.setAttribute(a,await dataUrl(f));
  }
  if(run){
   for(const n of root.querySelectorAll('script')){
    const type=(n.getAttribute('type')||'').trim().toLowerCase();
    if(type&&type!=='module'&&!/^(text|application)\/(x-)?(java|ecma)script$/.test(type))continue;
    if(n.hasAttribute('src')){
     const f=take(p.path,n.getAttribute('src'),'js');if(!f)continue;
     n.removeAttribute('src');n.textContent=(await f.text()).replace(/\r\n?/g,'\n').replace(/\0/g,'\ufffd').replace(/<\/script/gi,'<\\/script').replace(/<!--/g,'<\\!--');
     if(n.hasAttribute('defer')&&type!=='module')d.body?.append(n);
    }
    const code=n.textContent;
    if(type==='module'){n.removeAttribute('type');n.textContent=GUARD+'(async()=>{"use strict";'+code+'\n})();';d.body?.append(n)}
    else n.textContent=GUARD+code;
    hashes.push(await sha(n.textContent));
   }
   for(const n of root.querySelectorAll('*'))for(const a of [...n.attributes])if(/^on/i.test(a.name)){const code=GUARD+a.value;n.setAttribute(a.name,code);hashes.push(await sha(code))}
  }
  for(const t of root.querySelectorAll('template'))await clean(t.content);
 }
 await clean(d);
 const meta=(name,value)=>{const m=d.createElement('meta');m.setAttribute('http-equiv',name);m.setAttribute('content',value);return m};
 d.head.prepend(meta('Content-Security-Policy',"script-src "+(hashes.length?"'unsafe-hashes' "+[...new Set(hashes)].join(' '):"'none'")),meta('x-dns-prefetch-control','off'));
 return (d.doctype?'<!doctype html>':'')+d.documentElement.outerHTML;
}
async function frame(p,budget=4*1048576){
 const f=el('iframe');f.tabIndex=-1;f.title='Preview of '+p.title;
 f.setAttribute('sandbox',$('js').checked?'allow-scripts':'');/* never add allow-same-origin */
 f.srcdoc=await build(p,budget);return f;
}
/* live thumbnails only for small files; very large ones also need a click in the big view */
const LARGE=10*1048576, THUMB=2*1048576, HEAVY=10*1048576;
async function hashOf(t){if(!t)return'';try{const h=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t));return String.fromCharCode(...new Uint8Array(h))}catch{return t}}
async function analyse(file,path){
 const text=file.size<8e6?await file.text():'';
 /* big files are not parsed; look for scripts at both ends only */
 const ends=text?'':await file.slice(0,1e6).text()+await file.slice(-1e6).text();
 const d=new DOMParser().parseFromString(text,'text/html');
 const web=[...new Set((text.match(/(?:src|href)\s*=\s*["']https?:\/\/[^"'\/\s]+/gi)||[]).map(s=>s.split('//')[1].slice(0,200)))].slice(0,50);
 const colors={};(text.match(/#[0-9a-f]{6}\b/gi)||[]).forEach(c=>{c=c.toLowerCase();colors[c]=(colors[c]||0)+1});
 const scripts=d.querySelectorAll('script').length||(/<script[\s>]/i.test(ends)?1:0),images=d.querySelectorAll('img,svg').length;
 const heads=[...d.querySelectorAll('h1,h2,h3')].slice(0,40).map(h=>h.textContent.trim().slice(0,200)).filter(Boolean).slice(0,12);
 d.querySelectorAll('script,style').forEach(n=>n.remove());
 const body=(d.body?.textContent||'').replace(/\s+/g,' ').trim();
 return {file,path,hash:await hashOf(text),web,scripts,images,heads,title:d.title.trim().slice(0,300)||file.name,words:body?body.split(' ').length:0,
  hay:(path+' '+d.title+' '+body.slice(0,20000)).toLowerCase(),
  colors:Object.keys(colors).sort((a,b)=>colors[b]-colors[a]).slice(0,8)};
}
const SKIP=/^(node_modules|\.git|dist|build|out|vendor|\.next|\.cache|__pycache__|\.venv)$/i;
const cache=new Map();let handle=null,sig='',busyScan=false,pending=null,active=0,queue=[],gen=0;
const say=t=>$('status').textContent=t;
/* list is [File, path]; only new or changed pages are re-read */
async function load(list,keep){
 const next=list.map(([f,p])=>p+'|'+f.size+'|'+f.lastModified).sort().join('\n');
 if(keep&&next===sig)return;
 sig=next;all=new Map(list.map(([f,p])=>[p,f]));
 const out=[];
 for(const [f,p] of list){
  if(!/\.(html?|xhtml)$/i.test(f.name))continue;
  const key=p+'|'+f.size+'|'+f.lastModified;
  if(!cache.has(key))cache.set(key,await analyse(f,p));
  const page=cache.get(key);page.file=f;out.push(page);
 }
 pages=out;
 const seen={};pages.forEach(p=>seen[p.hash]=(seen[p.hash]||0)+1);pages.forEach(p=>p.dupe=!!p.hash&&seen[p.hash]>1);
 if(!keep){folder='';pills.clear();opened.clear();$('q').value='';scrollTo(0,0)}
 chips();const y=scrollY;render();if(keep)scrollTo(0,y);
}
const dirOf=p=>p.path.split('/').slice(1,-1).join('/');
const pills=new Set(),opened=new Set();
const PILLS=[['dupe','Duplicates',p=>p.dupe],['large','Over 10 MB',p=>p.file.size>LARGE],['scripts','Has scripts',p=>p.scripts>0],['star','★ Starred',p=>favs.has(p.path)]];
const inFolder=p=>!folder||(dirOf(p)+'/').startsWith(folder+'/');
const passes=p=>PILLS.every(([id,,test])=>!pills.has(id)||test(p));
/* names come from disk: only ever set them as text */
function row(tag,key,name,count,twisty){
 const n=el(tag,'row'+(folder===key?' on':''));n.dataset.key=key;n.title=key||name;
 if(folder===key)n.setAttribute('aria-current','true');
 n.append(el('span','tw',twisty?'▶':''),el('span','nm',name),el('span','ct',count));return n;
}
function pick(key){folder=key;chips();render();scrollTo(0,0);[...$('chips').querySelectorAll('.row')].find(n=>n.dataset.key===key)?.focus({preventScroll:true})}
function branch(node){
 return [...node.kids.values()].sort((a,b)=>a.name.localeCompare(b.name,undefined,{numeric:true})).map(k=>{
  if(!k.kids.size){const b=row('button',k.key,k.name,k.count);b.onclick=()=>pick(k.key);return b}
  const d=el('details'),s=row('summary',k.key,k.name,k.count,true),inner=el('div','branch');
  d.open=opened.has(k.key)||folder.startsWith(k.key+'/');
  d.ontoggle=()=>d.open?opened.add(k.key):opened.delete(k.key);
  /* arrow twists, name selects; Right and Left open and close from the keyboard */
  s.onclick=e=>{if(e.target.classList.contains('tw'))return;e.preventDefault();d.open=true;opened.add(k.key);pick(k.key)};
  s.onkeydown=e=>{if(e.key==='ArrowRight')d.open=true;else if(e.key==='ArrowLeft')d.open=false;else return;e.preventDefault()};
  inner.append(...branch(k));d.append(s,inner);return d;
 });
}
function chips(){
 const box=$('chips'),top=box.scrollTop;box.textContent='';box.hidden=!pages.length;if(!pages.length)return;
 const root={kids:new Map()};
 for(const p of pages){let node=root,key='';
  for(const name of dirOf(p).split('/').filter(Boolean)){key=key?key+'/'+name:name;
   if(!node.kids.has(name))node.kids.set(name,{name,key,count:0,kids:new Map()});
   node=node.kids.get(name);node.count++}}
 const bar=el('div');bar.id='pills';bar.setAttribute('role','group');bar.setAttribute('aria-label','Quick filters');
 const here=pages.filter(inFolder);
 for(const [id,label,test] of PILLS){
  const b=el('button','pill',label);b.append(el('i','',here.filter(test).length));b.setAttribute('aria-pressed',pills.has(id));
  b.onclick=()=>{pills.has(id)?pills.delete(id):pills.add(id);chips();render();scrollTo(0,0)};bar.append(b)}
 const all_=row('button','','All pages',pages.length);all_.onclick=()=>pick('');
 const tree=el('nav');tree.id='tree';tree.setAttribute('aria-label','Folders');tree.append(all_,...branch(root));
 const t=el('button','','Expand all');t.id='toggle';
 t.onclick=()=>{const ds=[...tree.querySelectorAll('details')],open=ds.some(d=>!d.open);ds.forEach(d=>d.open=open);t.textContent=open?'Collapse all':'Expand all'};
 box.append(bar);if(tree.querySelector('details'))box.append(t);box.append(tree);box.scrollTop=top;
}
function scale(t){const f=t.querySelector('iframe');if(!f)return;const k=t.clientWidth/vw;
 Object.assign(f.style,{width:vw+'px',height:t.clientHeight/k+'px',transform:'scale('+k+')'})}
const ro=new ResizeObserver(es=>es.forEach(e=>scale(e.target)));
/* at most 2 previews load at once */
function pump(){
 while(active<2&&queue.length){
  const t=queue.shift();if(!t.want||!t.isConnected||t.querySelector('iframe')){t.queued=false;continue}
  active++;const g=gen;
  const done=()=>{if(done.ran)return;done.ran=true;t.queued=false;if(g===gen){active--;pump()}};
  frame(t.page).then(f=>{if(!t.want||!t.isConnected)return done();f.onload=done;setTimeout(done,3000);t.prepend(f);scale(t)}).catch(done);
 }
}
function render(){
 io?.disconnect();ro.disconnect();queue=[];active=0;gen++;
 const q=$('q').value.toLowerCase().trim(),s=$('sort').value;
 const by={new:(a,b)=>b.file.lastModified-a.file.lastModified,old:(a,b)=>a.file.lastModified-b.file.lastModified,name:(a,b)=>a.title.localeCompare(b.title),size:(a,b)=>b.file.size-a.file.size,folder:(a,b)=>a.path.localeCompare(b.path)};
 shown=pages.filter(p=>(!q||p.hay.includes(q))&&inFolder(p)&&passes(p)).sort(by[s]);
 const g=$('grid');g.textContent='';g.classList.toggle('phone',vw===390);
 $('empty').hidden=shown.length>0;
 $('empty').querySelector('h2').textContent=pages.length?'No pages match':'Open a folder';
 say(pages.length?shown.length+' of '+pages.length+' pages':'');
 io=new IntersectionObserver(es=>es.forEach(e=>{
  const t=e.target;t.want=e.isIntersecting;
  if(!t.want){t.querySelector('iframe')?.remove();return}
  if(!t.queued&&!t.querySelector('iframe')){t.queued=true;queue.push(t);pump()}
 }),{rootMargin:'200px'});
 shown.forEach((p,i)=>{
  const card=el('article','card'),inner=el('div','inner'),open=el('button','open'),t=el('div','thumb'),info=el('div','info');
  t.page=p;open.setAttribute('aria-label','Open '+p.title);
  info.append(el('b','',p.heads[0]||p.title),el('div','',p.words.toLocaleString()+' words'+(p.scripts?' · has scripts':'')+(p.web.length?' · web links':'')+(p.dupe?' · duplicate':'')));
  t.append(info);
  const m=el('div','meta');
  const line=el('span','line');line.append(el('span','pillsize'+(p.file.size>LARGE?' big':''),size(p.file.size)),el('small','',when(p.file.lastModified)));
  m.append(el('strong','',p.title),line,el('small','path',p.path));
  open.append(t,m);open.onclick=()=>show(i);
  const star=el('button','star');const paint=()=>{star.textContent=favs.has(p.path)?'★':'☆';star.setAttribute('aria-pressed',favs.has(p.path))};
  star.setAttribute('aria-label','Star '+p.title);paint();
  star.onclick=()=>{favs.has(p.path)?favs.delete(p.path):favs.add(p.path);saveFavs();
   paint();chips();if(pills.has('star'))render()};
  inner.append(open);card.append(inner,star);g.append(card);
  /* no live preview for huge files, or pages that are blank without scripts */
  const why=p.file.size>THUMB?size(p.file.size)+' file. Click to preview.':!$('js').checked&&p.scripts&&p.words<5&&!p.images?'Needs page scripts to draw':'';
  if(why)t.prepend(el('div','blank',why));else{io.observe(t);ro.observe(t)}
 });
}
/* remembered folder */
const db=()=>new Promise((ok,no)=>{const r=indexedDB.open('previewww',1);r.onupgradeneeded=()=>r.result.createObjectStore('k');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
async function idb(value){const d=await db();return new Promise((ok,no)=>{const tx=d.transaction('k',value?'readwrite':'readonly'),st=tx.objectStore('k'),r=value?st.put(value,'dir'):st.get('dir');tx.oncomplete=()=>{d.close();ok(r.result)};tx.onerror=()=>no(tx.error)})}
async function scanDir(dir,prefix,depth,out){
 for await(const [name,h] of dir.entries()){
  if(h.kind==='file'){try{out.push([await h.getFile(),prefix+name])}catch{}}
  else if(depth<6&&!SKIP.test(name))await scanDir(h,prefix+name+'/',depth+1,out);
 }
}
async function scan(keep){
 if(!handle)return;if(busyScan){pending=keep&&pending!==false;return}
 busyScan=true;const h=handle;
 try{if(!keep)say('Scanning…');const out=[];await scanDir(h,h.name+'/',0,out);if(h===handle)await load(out,keep)}
 catch(e){say('Could not read the folder. Open it again.')}
 busyScan=false;
 if(pending!==null){const k=pending;pending=null;scan(k)}
}
async function use(h){handle=h;sig='';$('refresh').hidden=false;$('reconnect').hidden=true;if(saving)try{await idb(h)}catch{}await scan(false)}
async function choose(){
 if(!window.showDirectoryPicker)return $('pick').click();
 try{await use(await showDirectoryPicker({mode:'read'}))}catch(e){if(e.name==='AbortError')say('If Chrome refused that folder, use Open any folder.');else $('pick').click()}
}
(async()=>{if(saving)try{const h=await idb();if(!h||handle)return;
 if(await h.queryPermission({mode:'read'})==='granted')return use(h);
 const b=$('reconnect');b.hidden=false;b.textContent='Reconnect '+h.name;
 b.onclick=async()=>{if(await h.requestPermission({mode:'read'})==='granted')use(h)}}catch{}})();
function fit(){const s=$('stage'),f=s.querySelector('iframe');if(!f)return;const w=pw||s.clientWidth,k=Math.min(1,s.clientWidth/w);
 Object.assign(f.style,{width:w+'px',height:s.clientHeight/k+'px',transform:'scale('+k+')',left:(s.clientWidth-w*k)/2+'px'})}
let turn=0;
async function show(i){
 idx=(i+shown.length)%shown.length;const p=shown[idx],mine=++turn;
 if(!$('big').open)$('big').showModal();
 $('ptitle').textContent=p.title+'  ('+(idx+1)+' of '+shown.length+')';
 $$('#pdevice button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.w===pw));
 const side=$('side');side.textContent='';
 const dl=el('dl');for(const [k,v] of [['Path',p.path],['Modified',when(p.file.lastModified)],['Size',size(p.file.size)],['Words',p.words.toLocaleString()],['Graphics',p.images],['Script tags',p.scripts]])dl.append(el('dt','',k),el('dd','',v));
 side.append(dl);
 if(p.colors.length){const sw=el('div','sw');p.colors.forEach(c=>{const b=el('i');b.style.background=c;b.title=c;sw.append(b)});side.append(el('h3','','Colours in the file'),sw)}
 for(const [h,l] of [['Outline',p.heads],['Web addresses referenced',p.web]])if(l.length){const u=el('ul');l.forEach(x=>u.append(el('li','',x)));side.append(el('h3','',h),u)}
 const stage=$('stage');stage.textContent='';
 const draw=async()=>{const f=await frame(p,60e6);if(mine!==turn)return;stage.replaceChildren(f);fit()};
 if(p.file.size<=HEAVY)return draw();
 const box=el('div','blank'),go=el('button','primary','Preview anyway');
 box.append(el('p','',p.title+' is '+size(p.file.size)+'. Previewing it can freeze this tab.'),go);
 go.onclick=()=>{go.disabled=true;go.textContent='Loading…';setTimeout(draw,50)};stage.append(box);
}
new ResizeObserver(fit).observe($('stage'));
$$('[data-pick]').forEach(b=>b.onclick=choose);
$$('[data-any]').forEach(b=>b.onclick=()=>$('pick').click());
/* one-off file list: no handle, so nothing to remember or refresh */
const oneOff=list=>{handle=null;sig='';$('refresh').hidden=true;$('reconnect').hidden=true;load(list)};
$('pick').onchange=e=>{oneOff([...e.target.files].map(f=>[f,f.webkitRelativePath||f.name]).filter(([,p])=>!p.split('/').slice(1,-1).some((d,i)=>i>=6||SKIP.test(d))));e.target.value=''};
$('refresh').onclick=()=>scan(true);
const back=()=>{if(handle&&!document.hidden&&!$('big').open)scan(true)};
addEventListener('focus',back);document.addEventListener('visibilitychange',back);
async function walk(entry,out,depth){
 if(entry.isFile)out.push([await new Promise((a,b)=>entry.file(a,b)),entry.fullPath.slice(1)]);
 else if(depth===0||(depth<=6&&!SKIP.test(entry.name))){const r=entry.createReader();let batch;do{batch=await new Promise((a,b)=>r.readEntries(a,b));for(const c of batch)await walk(c,out,depth+1)}while(batch.length)}
}
addEventListener('dragover',e=>{e.preventDefault();document.body.classList.add('drag')});
addEventListener('dragleave',e=>{if(!e.relatedTarget)document.body.classList.remove('drag')});
addEventListener('drop',async e=>{e.preventDefault();document.body.classList.remove('drag');
 const items=[...e.dataTransfer.items].filter(i=>i.kind==='file');
 const handles=items.map(i=>i.getAsFileSystemHandle?i.getAsFileSystemHandle().catch(()=>null):null);
 const entries=items.map(i=>i.webkitGetAsEntry()).filter(Boolean);
 const h=items.length===1?await handles[0]:null;
 if(h?.kind==='directory')return use(h);
 const out=[];for(const x of entries)await walk(x,out,0);if(out.length)oneOff(out)});
let typing;$('q').oninput=()=>{clearTimeout(typing);typing=setTimeout(render,150)};$('view').onclick=e=>{const v=e.target.dataset.v;if(!v)return;$('grid').classList.toggle('list',v==='list');$$('#view button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v))};$('sort').onchange=render;$('js').onchange=render;
$('zoom').oninput=e=>document.documentElement.style.setProperty('--w',e.target.value+'px');
$('device').onclick=e=>{const w=+e.target.dataset.w;if(!w)return;vw=w;$$('#device button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.w===w));render()};
$('pdevice').onclick=e=>{if(e.target.dataset.w==null)return;pw=+e.target.dataset.w;$$('#pdevice button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.w===pw));fit()};
$('remrow').hidden=!canSave;$('remember').checked=saving;
$('remember').onchange=async e=>{saving=e.target.checked;if(!saving){forget();return say('Saved folder and stars removed from this browser.')}
 try{localStorage.setItem('previewww-remember','1');saveFavs();if(handle)await idb(handle)}catch{}say('Folder and stars will be remembered.')};
$('theme').onclick=()=>{const r=document.documentElement,light=r.dataset.theme==='dark';r.dataset.theme=light?'light':'dark';$('theme').textContent=light?'Dark theme':'Light theme'};
$('prev').onclick=()=>show(idx-1);$('next').onclick=()=>show(idx+1);$('close').onclick=()=>$('big').close();
$('big').onclose=()=>{turn++;$('stage').textContent=''};
addEventListener('keydown',e=>{
 if($('big').open){if(e.key==='ArrowLeft')show(idx-1);if(e.key==='ArrowRight')show(idx+1)}
 else if(e.key==='/'&&document.activeElement!==$('q')){e.preventDefault();$('q').focus()}
});
