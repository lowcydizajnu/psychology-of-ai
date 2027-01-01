// Reads the studies from data/base.json. Saved and read marks stay in this browser.
(()=>{const data=fetch('data/base.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error(r.status);return r.json()});
const snap=(id,v)=>({id,exists:!!v,data:()=>v}),KEY='psyai-marks',marks=()=>{try{return JSON.parse(localStorage.getItem(KEY)||'{}')}catch{return{}}};
const db={collection:c=>c.startsWith('data/users/')?{doc:id=>({set:async v=>{const m=marks();m[id]=v;localStorage.setItem(KEY,JSON.stringify(m))}}),onSnapshot:f=>f({docs:Object.entries(marks()).map(([i,v])=>snap(i,v))})}
:{onSnapshot:(f,e)=>data.then(d=>f({docs:d[c].map(({id,...v})=>snap(id,v))}),e)},doc:p=>({onSnapshot:(f,e)=>data.then(d=>f(snap(p,d.meta[p.split('/')[1]])),e)})};
const downloads={save:async({filename,data})=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type:'text/plain;charset=utf-8'}));a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}};
window.claude={use:async n=>({db,downloads,user:{id:async()=>'me'}})[n]||null}})();
