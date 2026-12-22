#!/usr/bin/env node
// DIAGNOSTIC ONLY — Currier A/B K1a comparison. No path verdict.
// Usage from repository root:
// node outputs/diagnostic/records-split-ab-k1a.js [input] [raw-json-output] [csv-output]
"use strict";
const fs=require("node:fs");
const path=require("node:path");
const crypto=require("node:crypto");
const input=process.argv[2]||"inputs/ZL3b-n.txt";
const rawOutput=process.argv[3]||"outputs/diagnostic/records-split-ab-raw.json";
const csvOutput=process.argv[4]||"outputs/diagnostic/records-split-ab-table.csv";
const EXPECTED_BYTES=411671;
const EXPECTED_SHA="bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc";
const EXPECTED={lines:3690,words:32396,units:146741,pairs:114345,alphabet:31};
const LIG=["cth","ckh","cph","cfh","ch","sh"];
const raw=fs.readFileSync(input);
const inputSha=crypto.createHash("sha256").update(raw).digest("hex");
if(raw.length!==EXPECTED_BYTES||inputSha!==EXPECTED_SHA)throw new Error("DIAGNOSTIC_STOP: source hash mismatch");
const text=raw.toString("utf8");
function sha(s){return crypto.createHash("sha256").update(s,"utf8").digest("hex");}
function assert(ok,msg){if(!ok)throw new Error("DIAGNOSTIC_STOP: "+msg);}
function su(word){const out=[];for(let i=0;i<word.length;){const g=LIG.find(x=>word.startsWith(x,i));if(g){out.push(g);i+=g.length;}else{out.push(word[i]);i++;}}return out;}
function cleanWords(body){
 let b=body.replace(/\[([^:\]]*):[^\]]*\]/g,"$1").replace(/\{[^}]*\}/g,"").replace(/<[^>]*>/g,"").replace(/@\d+;?/g,"").replace(/\d+/g,"");
 b=b.replace(/[.,\-]/g," ").replace(/[!?;:'"()\[\]{}%$&*+=_\/\\|~^#]/g,"");
 return b.trim().split(/\s+/).filter(Boolean);
}
const pageMeta=new Map(),rows=[];
for(const line of text.split(/\r?\n/)){
 let m=line.match(/^<([^,>]+)>\s*<!\s*(.*?)>/);
 if(m){
  const lm=m[2].match(/\$L=(\S+)/),im=m[2].match(/\$I=(\S+)/);
  pageMeta.set(m[1],{L:lm?lm[1]:null,I:im?im[1]:"?"});
  continue;
 }
 m=line.match(/^<([^,>]+),([^>]+)>\s*(.*)/);
 if(!m)continue;
 const [,locus,type,body]=m;
 if(type!=="@P0"&&type!=="+P0")continue;
 const words=cleanWords(body);
 if(words.length<4)continue;
 const page=locus.split(".")[0],meta=pageMeta.get(page)||{L:null,I:"?"};
 rows.push({locus,page,section:meta.I||"?",type,currier:meta.L==="A"||meta.L==="B"?meta.L:"UNKNOWN",header_L:meta.L,words});
}
const totals={lines:rows.length,words:0,units:0,pairs:0,alphabet:0},alphabet=new Set();
for(const r of rows)for(const w of r.words){totals.words++;const units=su(w);totals.units+=units.length;totals.pairs+=Math.max(0,units.length-1);for(const u of units)alphabet.add(u);}
totals.alphabet=alphabet.size;
for(const k of Object.keys(EXPECTED))assert(totals[k]===EXPECTED[k],"reference total mismatch "+k+": "+totals[k]);
const pageHeaderCounts={A:0,B:0,UNKNOWN:0,other_L_values:{}};
for(const m of pageMeta.values()){
 if(m.L==="A"||m.L==="B")pageHeaderCounts[m.L]++;
 else{pageHeaderCounts.UNKNOWN++;if(m.L!==null)pageHeaderCounts.other_L_values[m.L]=(pageHeaderCounts.other_L_values[m.L]||0)+1;}
}
const rowCounts={A:0,B:0,UNKNOWN:0};
for(const r of rows)rowCounts[r.currier]++;
const untaggedPages=[...pageMeta.entries()].filter(([,m])=>m.L===null).map(([p])=>p).sort();
const unknownRows=rows.filter(r=>r.currier==="UNKNOWN");
function reservedCount(n){return Math.floor((3*n+10)/20);}
function learnCount(n){return Math.floor((7*n+5)/10);}
function membershipHash(loci){return sha(loci.slice().sort().join("\n")+"\n");}
function splitBySection(groupRows){
 const bySection=new Map();
 for(const r of groupRows){if(!bySection.has(r.section))bySection.set(r.section,[]);bySection.get(r.section).push(r);}
 const parts={learn:[],selection:[],heldout:[]};
 for(const section of [...bySection.keys()].sort()){
  const ordered=bySection.get(section).slice().sort((a,b)=>{
   const ah=sha(a.locus+"42"),bh=sha(b.locus+"42");
   return ah<bh?-1:ah>bh?1:a.locus<b.locus?-1:a.locus>b.locus?1:0;
  });
  const wordCount=ordered.reduce((n,r)=>n+r.words.length,0);
  const nHeld=wordCount<200?0:reservedCount(ordered.length);
  const held=ordered.slice(0,nHeld),rest=ordered.slice(nHeld),nLearn=learnCount(rest.length);
  parts.heldout.push(...held);parts.learn.push(...rest.slice(0,nLearn));parts.selection.push(...rest.slice(nLearn));
 }
 const counts=Object.fromEntries(Object.entries(parts).map(([k,v])=>[k,{lines:v.length,words:v.reduce((n,r)=>n+r.words.length,0)}]));
 const hashes=Object.fromEntries(Object.entries(parts).map(([k,v])=>[k,membershipHash(v.map(r=>r.locus))]));
 return {parts,counts,hashes};
}
function extractTemplate(learnRows){
 const lengthCounts=new Map();
 for(const r of learnRows)lengthCounts.set(r.words.length,(lengthCounts.get(r.words.length)||0)+1);
 const highest=Math.max(...lengthCounts.values());
 const L=Math.min(...[...lengthCounts].filter(([,n])=>n===highest).map(([length])=>length));
 const same=learnRows.filter(r=>r.words.length===L),slots=[];
 for(let p=0;p<L;p++){
  const counts=new Map();
  for(const r of same){const v=r.words[p].toLowerCase();counts.set(v,(counts.get(v)||0)+1);}
  const ordered=[...counts].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:a[0]>b[0]?1:0));
  const inventory80=[];let accumulated=0;
  for(const [value,n] of ordered){inventory80.push(value);accumulated+=n;if(accumulated>=0.80*same.length)break;}
  slots.push({
   slot:p+1,n:same.length,distinct:counts.size,inventory80,
   inventory80_size:inventory80.length,inventory80_share:accumulated/same.length,
   type:inventory80.length<=30?"closed":"open"
  });
 }
 return {L_star:L,n_learn_L:same.length,slots,degenerate:!slots.some(s=>s.type==="closed")};
}
function runK1a(learnRows,selectionRows){
 const template=extractTemplate(learnRows),L=template.L_star;
 const sets=template.slots.map(s=>new Set(s.inventory80));
 const slotMatches=Array(L).fill(0),slotObserved=Array(L).fill(0);
 const classCounts={CORRECT:0,ACCEPTABLE:0,INVALID:0},classified=[];
 let N=0,D=0;
 for(const row of selectionRows){
  const e=row.words,den=Math.max(L,e.length);D+=den;let matched=0;
  for(let p=0;p<Math.min(L,e.length);p++){
   slotObserved[p]++;
   if(sets[p].has(e[p].toLowerCase())){matched++;slotMatches[p]++;N++;}
  }
  const rowCoverage=den?matched/den:0;
  const status=e.length===L&&matched===L?"CORRECT":rowCoverage>0.80?"ACCEPTABLE":"INVALID";
  classCounts[status]++;
  classified.push({locus:row.locus,words:e.length,matched_cells:matched,denominator:den,row_coverage:rowCoverage,status});
 }
 return {
  L_star:L,n_learn_L:template.n_learn_L,learn_lines:learnRows.length,selection_lines:selectionRows.length,
  slots:template.slots,N,D,coverage:D?N/D:null,threshold:0.80,comparison:">",
  slot_matches:slotMatches,slot_observed:slotObserved,class_counts:classCounts,
  class_definition:{
   CORRECT:"length == L* and every expected cell matches the positional inventory",
   ACCEPTABLE:"not CORRECT and row coverage matches/max(L*, row length) > 0.80",
   INVALID:"row coverage <= 0.80"
  },
  selection_classifications:classified
 };
}
const groups={};
for(const label of ["A","B"]){
 const groupRows=rows.filter(r=>r.currier===label);
 const split=splitBySection(groupRows);
 const k1a=runK1a(split.parts.learn,split.parts.selection);
 groups[label]={
  pages:pageHeaderCounts[label],input_lines:groupRows.length,
  split_counts:split.counts,split_membership_sha256:split.hashes,K1a:k1a
 };
}
const comparison={
 coverage_B_minus_A:groups.B.K1a.coverage-groups.A.K1a.coverage,
 coverage_ratio_B_over_A:groups.B.K1a.coverage/groups.A.K1a.coverage,
 classes_A:groups.A.K1a.class_counts,classes_B:groups.B.K1a.class_counts
};
const output={
 diagnostic:true,official_attempt:false,path_verdict:false,
 source:{file:input,bytes:raw.length,sha256:inputSha},
 base_totals:totals,
 page_header_currier_counts:pageHeaderCounts,row_currier_counts:rowCounts,
 unknown:{pages:pageHeaderCounts.UNKNOWN,rows:unknownRows.length,other_L_values:pageHeaderCounts.other_L_values,untagged_pages:untaggedPages,rows_by_locus:unknownRows.map(r=>r.locus)},
 split_rule:"Split A and B independently, within each $I section: order by SHA256(locus_id + '42') then locus; heldout=floor((3n+10)/20), except sections with <200 words have zero heldout; learn=floor((7*remaining+5)/10); remainder=selection.",
 K1a_rule:"Corrected cell coverage: per-position inventory80 from learn entries of length L*; N=matching selection cells; D=sum(max(L*, row_length)) over all selection entries; coverage=N/D; strict threshold >0.80. Reported separately for A and B, not a path verdict.",
 row_class_rule:"Descriptive comparison rubric only: CORRECT iff row length=L* and all expected cells match; ACCEPTABLE iff not CORRECT and row coverage>0.80; INVALID iff row coverage<=0.80. Not a rule in the recovered lock.",
 groups,comparison
};
const headers=["row_type","currier","pages","input_lines","learn_lines","selection_lines","heldout_lines","L_star","n_learn_L","N","D","coverage","CORRECT","ACCEPTABLE","INVALID","threshold","comparison","slot","distinct_values","inventory80_size","inventory80_share","kind","slot_matches","slot_observed","locus","words","matched_cells","denominator","row_coverage","status","page"];
const tableRows=[];
for(const label of ["A","B"]){
 const g=groups[label],k=g.K1a;
 tableRows.push({row_type:"GROUP_SUMMARY",currier:label,pages:g.pages,input_lines:g.input_lines,learn_lines:g.split_counts.learn.lines,selection_lines:g.split_counts.selection.lines,heldout_lines:g.split_counts.heldout.lines,L_star:k.L_star,n_learn_L:k.n_learn_L,N:k.N,D:k.D,coverage:k.coverage,CORRECT:k.class_counts.CORRECT,ACCEPTABLE:k.class_counts.ACCEPTABLE,INVALID:k.class_counts.INVALID,threshold:0.80,comparison:">"});
 for(const s of k.slots)tableRows.push({row_type:"SLOT",currier:label,L_star:k.L_star,slot:s.slot,distinct_values:s.distinct,inventory80_size:s.inventory80_size,inventory80_share:s.inventory80_share,kind:s.type,slot_matches:k.slot_matches[s.slot-1],slot_observed:k.slot_observed[s.slot-1]});
 for(const r of k.selection_classifications)tableRows.push({row_type:"SELECTION_ENTRY",currier:label,L_star:k.L_star,locus:r.locus,words:r.words,matched_cells:r.matched_cells,denominator:r.denominator,row_coverage:r.row_coverage,status:r.status});
}
for(const page of untaggedPages)tableRows.push({row_type:"UNTAGGED_PAGE",currier:"UNKNOWN",page});
for(const r of unknownRows)tableRows.push({row_type:"UNTAGGED_ENTRY",currier:"UNKNOWN",locus:r.locus,words:r.words.length});
const csvEscape=x=>{const s=x===undefined||x===null?"":String(x);return /[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;};
const csv=[headers.join(","),...tableRows.map(r=>headers.map(h=>csvEscape(r[h])).join(","))].join("\n")+"\n";
fs.mkdirSync(path.dirname(rawOutput),{recursive:true});
fs.mkdirSync(path.dirname(csvOutput),{recursive:true});
fs.writeFileSync(rawOutput,JSON.stringify(output,null,2)+"\n","utf8");
fs.writeFileSync(csvOutput,csv,"utf8");
process.stdout.write(JSON.stringify({
 diagnostic:true,official_attempt:false,path_verdict:false,
 source:output.source,page_header_currier_counts:pageHeaderCounts,row_currier_counts:rowCounts,
 unknown:{pages:output.unknown.pages,rows:output.unknown.rows},
 A:{learn:groups.A.split_counts.learn.lines,selection:groups.A.split_counts.selection.lines,heldout:groups.A.split_counts.heldout.lines,L_star:groups.A.K1a.L_star,N:groups.A.K1a.N,D:groups.A.K1a.D,coverage:groups.A.K1a.coverage,classes:groups.A.K1a.class_counts},
 B:{learn:groups.B.split_counts.learn.lines,selection:groups.B.split_counts.selection.lines,heldout:groups.B.split_counts.heldout.lines,L_star:groups.B.K1a.L_star,N:groups.B.K1a.N,D:groups.B.K1a.D,coverage:groups.B.K1a.coverage,classes:groups.B.K1a.class_counts},
 coverage_B_minus_A:comparison.coverage_B_minus_A,raw_output:rawOutput,csv_output:csvOutput
},null,2)+"\n");
