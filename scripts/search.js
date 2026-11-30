// Bộ tìm kiếm dùng chung: build.py nhúng file này vào docs/index.html, check_search.js chạy nó bằng Node.
// Không phụ thuộc DOM. Dữ liệu từ đồng nghĩa nằm ở data/synonyms.json.
(function(root){
const N=s=>String(s==null?'':s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/đ/g,'d');
const words=s=>N(s).split(/[^a-z0-9]+/).filter(Boolean);
const STOPWORDS=new Set(['bi','la','toi','dang','gap','cua','can','gi','the','nao','lam','sao','cho','voi','mot','nhung','cac','va','tren','duoc','khong','kiem','tra','xem','tim','theo','co','thi','roi','khi','ve','check','checking','is','a','an','for','to','my','it','i','have','got','getting','please','how','of','in','on','bao','sao','huong','dan','giup','minh','nhu','nhe','a','oi','vay','ve']);

function createSearch(synGroups){
  const labels=new Map();
  const groups=(synGroups||[]).map(g=>g.map(p=>{const k=words(p).join(' ');if(k&&!labels.has(k))labels.set(k,p);return k}).filter(Boolean));
  const index=new Map();let maxLen=1;
  groups.forEach((g,gi)=>g.forEach(p=>{
    if(!index.has(p))index.set(p,[]);index.get(p).push(gi);
    maxLen=Math.max(maxLen,p.split(' ').length);
  }));
  function term(p){
    const alts=new Set([p]);
    (index.get(p)||[]).forEach(gi=>groups[gi].forEach(a=>alts.add(a)));
    return {raw:p,alts:[...alts]};
  }
  // Tách câu tìm thành các ý; cụm nhiều chữ có trong synonyms.json (ví dụ "khởi động lại") được giữ thành một ý.
  function parse(q){
    const toks=words(q),out=[];
    for(let i=0;i<toks.length;){
      let len=Math.min(maxLen,toks.length-i);
      while(len>=2&&!index.has(toks.slice(i,i+len).join(' ')))len--;
      if(len>=2){out.push(term(toks.slice(i,i+len).join(' ')));i+=len;continue}
      const t=toks[i++];
      if(!STOPWORDS.has(t))out.push(term(t));
    }
    return out;
  }
  // fields: [[văn bản, trọng số], ...], trường quan trọng nhất đặt trước.
  function prepare(fields){
    return fields.map(([text,w])=>({s:' '+words(text).join(' ')+' ',w})).filter(f=>f.s.length>2);
  }
  // Từ 1-2 ký tự (ha, pg, vm, ip) khớp nguyên từ; 3 ký tự khớp đầu từ; dài hơn khớp chuỗi con.
  // Từ đồng nghĩa tự thêm vào (strict) dưới 4 ký tự luôn khớp nguyên từ để tránh kết quả rác ("tat" trong "tất cả").
  function hit(s,alt,strict){
    if(alt.length<=2||strict&&alt.length<=3)return s.includes(' '+alt+' ')||s.includes(' '+alt+'s ');
    if(alt.length===3)return s.includes(' '+alt);
    return s.includes(alt);
  }
  // Ý chỉ là con số ("1", "3 osds") không bắt buộc khớp: người dùng hay gõ số lượng thực tế.
  const soft=t=>/^\d+$/.test(t.raw);
  // Trả 0 nếu có ý bắt buộc không khớp; ngược lại cộng điểm theo trường khớp tốt nhất của từng ý.
  // partial=true: cho phép thiếu ý (câu tự nhiên dài), trả {score, matched, need} để xếp sau kết quả khớp đủ.
  function score(doc,terms,partial){
    if(!terms.length)return partial?{score:0,matched:0,need:0}:0;
    let total=0,matched=0,need=0;
    for(const t of terms){
      let best=0;
      for(const f of doc)for(const a of t.alts){
        if(hit(f.s,a,a!==t.raw)){const v=f.w*(a===t.raw?1:0.8);if(v>best)best=v}
      }
      if(!soft(t))need++;
      if(best){total+=best;if(!soft(t))matched++}
      else if(!soft(t)&&!partial)return 0;
    }
    // Thưởng khi cả cụm (từ 2 ý) xuất hiện liền nhau trong một trường: "migration failed" trong tags của đúng case.
    if(terms.length>=2){const ph=' '+terms.map(t=>t.raw).join(' ')+' ';let pb=0;for(const f of doc)if(f.s.includes(ph)&&f.w>pb)pb=f.w;total+=pb}
    return partial?{score:total,matched,need}:total;
  }
  // Triage: đếm số ý khớp nguyên từ (cho phép gõ đảo 2 ký tự liền nhau với từ dài từ 4 ký tự).
  function transposed(a,b){
    if(a.length!==b.length)return false;
    let i=0;while(i<a.length&&a[i]===b[i])i++;
    return i+1<a.length&&a[i]===b[i+1]&&a[i+1]===b[i]&&a.slice(i+2)===b.slice(i+2);
  }
  function triageHits(text,terms){
    const s=' '+words(text).join(' ')+' ',ws=s.trim().split(' ');
    return terms.filter(t=>t.alts.some(a=>s.includes(' '+a+' ')||(a.length>=4&&!a.includes(' ')&&ws.some(w=>transposed(a,w))))).length;
  }
  const label=k=>labels.get(k)||k;
  return {N,words,parse,prepare,score,hit,triageHits,label};
}

// Bài viết Markdown: tách heading ## / ### thành mục lục, anchor theo cách GitHub tạo (để link thẳng tới mục).
function guideOutline(md){
  const toc=[],seen=new Map();
  let fence=false;
  String(md||'').split('\n').forEach(line=>{
    if(/^\s*```/.test(line)){fence=!fence;return}
    const m=!fence&&/^(#{2,3})\s+(.+?)\s*#*\s*$/.exec(line);
    if(!m)return;
    const text=m[2].replace(/\[([^\]]*)\]\([^)]*\)/g,'$1').replace(/[`*]/g,'').trim();
    let anchor=text.toLowerCase().replace(/[^\p{L}\p{N}\s_-]/gu,'').replace(/\s/g,'-');
    const n=seen.get(anchor)||0;seen.set(anchor,n+1);if(n)anchor+='-'+n;
    toc.push({level:m[1].length,text,anchor});
  });
  return toc;
}

// Dựng chỉ mục cho lệnh, case/runbook, script, bài viết và triage; query() trả kết quả đã xếp hạng.
// TOPICS.branches: chủ đề của từng nhóm lệnh; case/script/bài viết tự khai báo topics. LABELS: tên tiếng Việt.
function createIndex(engine,{DATA,CASES,SCRIPTS,TRIAGE,GUIDES=[],TOPICS={},LABELS={},LEARN={modules:[]}}){
  const SIDE={left:'proxmox pve',right:'ceph'},BT=TOPICS.branches||{},LB=LABELS.branches||{},LS=LABELS.subs||{};
  const commands=[];
  Object.entries(DATA).forEach(([side,branches])=>branches.forEach(b=>b.subs.forEach(s=>s.items.forEach(it=>{
    commands.push({b,s,it,topics:BT[b.id]||[],doc:engine.prepare([[it.c,8],[it.v,5],[it.p,4],[it.k,3],
      [[s.name,LS[s.name],b.name,LB[b.id]].filter(Boolean).join(' '),2],[SIDE[side],1]])});
  }))));
  const SCOPE={pve:'proxmox pve',ceph:'ceph'};
  const cases=CASES.map((c,index)=>({c,index,topics:c.topics||[],doc:engine.prepare([
    [c.title,8],[c.tags,4],[c.symptoms||c.goal,3],
    [[c.causes,c.prereq,(c.quick_reference||[]).map(x=>x.title+' '+x.text).join(' ')].filter(Boolean).join(' '),1],
    [c.steps.flatMap(st=>st.cmds||[]).join(' '),1],[SCOPE[c.scope]+(c.kind==='runbook'?' runbook':' case'),1]])}));
  const scripts=SCRIPTS.map((s,index)=>({s,index,topics:s.topics||[],doc:engine.prepare([
    [s.title,8],[s.tags,4],[s.goal,3],[s.notes+' '+s.usage.map(u=>u.c+' '+u.d).join(' ')+' script',1]])}));
  const guides=GUIDES.map((g,index)=>({g,index,topics:g.topics||[],toc:guideOutline(g.md),doc:null}));
  guides.forEach(x=>{x.doc=engine.prepare([[x.g.title,8],[x.g.tags,4],[x.g.summary,3],
    [x.toc.map(t=>t.text).join(' '),2],[(SCOPE[x.g.scope]||'')+' bài viết guide',1],[x.g.md,1]])});
  // Bài học tab Triển khai: tiêu đề và tags nặng nhất để câu "việc cần làm" (tạo cluster, cấu hình vlan) ra bài hướng dẫn trước.
  const lessons=[];(LEARN.modules||[]).forEach((m,mi)=>m.lessons.forEach((l,li)=>lessons.push({l,m,n:`${mi+1}.${li+1}`,index:lessons.length,topics:l.topics||[],doc:engine.prepare([
    [l.title,9],[l.tags,6],[l.goal,3],[(l.concepts||[]).map(c=>c.t).join(' '),3],[m.title,2],
    [[(l.concepts||[]).map(c=>c.d).join(' '),(l.steps||[]).map(s=>s.t).join(' '),(l.params||[]).map(p=>p.join(' ')).join(' ')].join(' '),1],
    [(l.steps||[]).flatMap(s=>s.cmds||[]).join(' ')+' bài học hướng dẫn triển khai lộ trình',1]])})));
  const rank=(list,terms,min)=>list.map(x=>({...x,score:engine.score(x.doc,terms)})).filter(x=>x.score>(min||0))
    .sort((a,b)=>b.score-a.score||(a.index||0)-(b.index||0));
  // Câu dài (từ 3 ý bắt buộc): thêm kết quả khớp phần lớn ý (>= 60%), điểm giảm một nửa, luôn đứng sau kết quả khớp đủ.
  function rankLoose(list,terms,min){
    const full=rank(list,terms,min),need=terms.filter(t=>!/^\d+$/.test(t.raw)).length;
    if(need<3||full.length>=5)return full;
    const got=new Set(full.map(x=>x.index)),floor=Math.ceil(need*0.6);
    const extra=list.filter(x=>!got.has(x.index)).map(x=>{const r=engine.score(x.doc,terms,true);return{...x,score:r.score*0.5,partial:true,matched:r.matched}})
      .filter(x=>x.matched>=floor&&x.score>(min||0)).sort((a,b)=>b.matched-a.matched||b.score-a.score);
    return full.concat(extra);
  }
  // Một lệnh có thể nằm ở nhiều nhóm (B18 gom lại lệnh của nhóm khác): kết quả chỉ hiện một lần, kèm các nhóm còn lại.
  function dedupe(list){
    const seen=new Map(),out=[];
    list.forEach(x=>{const k=x.it.c;if(seen.has(k)){const y=seen.get(k);if(x.b.id!==y.b.id&&!y.also.includes(x.b.id))y.also.push(x.b.id)}else{const y={...x,also:[]};seen.set(k,y);out.push(y)}});
    return out;
  }
  function query(q,topic){
    const terms=engine.parse(q||''),inTopic=x=>!topic||x.topics.includes(topic);
    if(!terms.length&&topic)  // chỉ chọn chủ đề, chưa gõ gì: liệt kê toàn bộ case/bài viết/script của chủ đề đó
      return {terms,browse:true,commandHits:[],commands:[],cases:cases.filter(inTopic),scripts:scripts.filter(inTopic),guides:guides.filter(inTopic),lessons:lessons.filter(inTopic),triage:[]};
    const hits=rank(commands.filter(inTopic),terms);
    const triage=terms.length<2?[]:TRIAGE.map(item=>({item,score:engine.triageHits(item.title+' '+item.aliases,terms)}))
      .filter(h=>h.score>=2).sort((a,b)=>b.score-a.score);
    return {terms,commandHits:hits,commands:dedupe(hits),cases:rankLoose(cases.filter(inTopic),terms),
      scripts:rank(scripts.filter(inTopic),terms),
      // Bài viết dài: chỉ khớp trong thân Markdown (trọng số 1) thì là nhiễu, cần mỗi ý trung bình chạm trường mạnh hơn.
      guides:rank(guides.filter(inTopic),terms,terms.length*1.5),
      lessons:rankLoose(lessons.filter(inTopic),terms,terms.length*1.5),triage};
  }
  return {commands,cases,scripts,guides,lessons,query};
}

if(typeof module!=='undefined'&&module.exports)module.exports={createSearch,createIndex,guideOutline,N};
else{root.createSearch=createSearch;root.createIndex=createIndex;root.guideOutline=guideOutline}
})(this);
