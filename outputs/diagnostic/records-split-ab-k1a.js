#!/usr/bin/env node
// DIAGNOSTIC ONLY — Currier A/B K1a comparison. No path verdict.
"use strict";
const fs=require("node:fs");
const crypto=require("node:crypto");
const input=process.argv[2]||"inputs/ZL3b-n.txt";
const raw=fs.readFileSync(input);
const expectedBytes=411671;
const expectedSha="bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc";
const digest=crypto.createHash("sha256").update(raw).digest("hex");
if(raw.length!==expectedBytes||digest!==expectedSha)throw new Error("DIAGNOSTIC_STOP: source hash mismatch");
const text=raw.toString("utf8");
const LIG=["cth","ckh","cph","cfh","ch","sh"];
function sha(s){return crypto.createHash("sha256").update(s,"utf8").digest("hex");}
function cleanWords(raw){
 let b=raw.replace(/\[([^:\]]*):[^\]]*\]/g,"$1").replace(/\{[^}]*\}/g,"").replace(/<[^>]*>/g,"").replace(/@\d+;?/g,"").replace(/\d+/g,"");
 b=b.replace(/[.,\-]/g," ").replace(/[!?;:'"()\[\]{}%$&*+=_\/\\|~^#]/g,"");
 return b.trim().split(/\s+/).filter(Boolean);
}
const pageMeta=new Map(),rows=[];
for(const line of text.split(/\r?\n/)){
 let m=line.match(/^<([^,>]+)>\s*<!\s*(.*?)>/);
 if(m){const a=m[2].match(/\$L=(\S+)/),i=m[2].match(/\$I=(\S+)/);pageMeta.set(m[1],{L:a?a[1]:null,I:i?i[1]:"?"});continue;}
 m=line.match(/^<([^,>]+),([^>]+)>\s*(.*)/);
 if(m){const [,locus,type,body]=m;if(type!=="@P0"&&type!=="+P0")continue;const words=cleanWords(body);if(words.length<4)continue;const page=locus.split(".")[0],meta=pageMeta.get(page)||{L:null,I:"?"};rows.push({locus,section:meta.I||"?",currier:meta.L==="A"||meta.L==="B"?meta.L:"UNKNOWN",words});}
}
function reserved(n){return Math.floor((3*n+10)/20);}
function trainN(n){return Math.floor((7*n+5)/10);}
function split(rs){
 const by=new Map();for(const r of rs){if(!by.has(r.section))by.set(r.section,[]);by.get(r.section).push(r);}
 const parts={learn:[],selection:[],heldout:[]};
 for(const sec of [...by.keys()].sort()){
  const a=by.get(sec).slice().sort((x,y)=>{const hx=sha(x.locus+"42"),hy=sha(y.locus+"42");return hx<hy?-1:hx>hy?1:x.locus<y.locus?-1:x.locus>y.locus?1:0;});
  const words=a.reduce((n,r)=>n+r.words.length,0),h=words<200?0:reserved(a.length),held=a.slice(0,h),rest=a.slice(h),n=trainN(rest.length);
  parts.heldout.push(...held);parts.learn.push(...rest.slice(0,n));parts.selection.push(...rest.slice(n));
 }
 return parts;
}
function template(learn){
 const cc=new Map();for(const r of learn)cc.set(r.words.length,(cc.get(r.words.length)||0)+1);
 const max=Math.max(...cc.values()),L=Math.min(...[...cc].filter(x=>x[1]===max).map(x=>x[0]));
 const same=learn.filter(r=>r.words.length===L),slots=[];
 for(let p=0;p<L;p++){
  const c=new Map();for(const r of same){const v=r.words[p].toLowerCase();c.set(v,(c.get(v)||0)+1);}
  const a=[...c].sort((x,y)=>y[1]-x[1]||(x[0]<y[0]?-1:x[0]>y[0]?1:0));
  let n=0;const inv=[];for(const [v,k] of a){inv.push(v);n+=k;if(n>=.8*same.length)break;}
  slots.push({slot:p+1,distinct:c.size,inventory80:inv,inventory80_size:inv.length,inventory80_share:n/same.length,type:inv.length<=30?"closed":"open"});
 }
 return {L_star:L,n_learn_L:same.length,slots};
}
function score(learn,selection){
 const t=template(learn),L=t.L_star,sets=t.slots.map(s=>new Set(s.inventory80));
 let N=0,D=0;const bySlot=Array(L).fill(0),obs=Array(L).fill(0),classes={CORRECT:0,ACCEPTABLE:0,INVALID:0},entries=[];
 for(const r of selection){
  const e=r.words,d=Math.max(L,e.length);D+=d;let m=0;
  for(let p=0;p<Math.min(L,e.length);p++){obs[p]++;if(sets[p].has(e[p].toLowerCase())){m++;bySlot[p]++;}}
  N+=m;const ratio=m/d,status=e.length===L&&m===L?"CORRECT":ratio>.8?"ACCEPTABLE":"INVALID";
  classes[status]++;entries.push({locus:r.locus,words:e.length,matched_cells:m,denominator:d,row_coverage:ratio,status});
 }
 return {template:t,N,D,coverage:N/D,slot_matches:bySlot,slot_observed:obs,classes,entries};
}
const out={diagnostic:true,official_attempt:false,path_verdict:false,source:{file:input,bytes:raw.length,sha256:digest},groups:{},unknown:{pages:0,rows:0}};
for(const g of ["A","B"]){const rs=rows.filter(r=>r.currier===g),p=split(rs);out.groups[g]={input_rows:rs.length,learn:p.learn.length,selection:p.selection.length,heldout:p.heldout.length,...score(p.learn,p.selection)};}
const pg={};for(const [page,m] of pageMeta){const k=m.L==="A"||m.L==="B"?m.L:"UNKNOWN";pg[k]=(pg[k]||0)+1;}
out.page_header_counts=pg;
out.unknown.pages=pg.UNKNOWN||0;out.unknown.rows=rows.filter(r=>r.currier==="UNKNOWN").length;
process.stdout.write(JSON.stringify(out,null,2)+"\n");
