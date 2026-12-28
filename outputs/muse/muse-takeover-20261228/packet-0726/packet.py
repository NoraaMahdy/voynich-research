import csv, json, hashlib, collections, pathlib
base = pathlib.Path(__file__).parent
src = base/"inputs/pairs-final-0711.csv"
h = hashlib.sha256(src.read_bytes()).hexdigest()
rows = list(csv.DictReader(open(src, newline='', encoding='utf-8')))
named = [r for r in rows if r['a_label']!='NC' and r['b_label']!='NC']
dis = [r for r in named if r['a_label']!=r['b_label']]
agree = [r for r in named if r['a_label']==r['b_label']]
step1 = "PACKET_BASE_MATCH" if (len(dis)==189 and len(named)==304) else "PACKET_BASE_MISMATCH_STOP"
conf = collections.Counter(tuple(sorted((r['a_label'],r['b_label']))) for r in dis)
pages = collections.Counter(r['page'] for r in dis)
top_pair, top_n = conf.most_common(1)[0] if conf else (None,0)
top_share = top_n/len(dis) if dis else 0
step2 = "SINGLE_BOUNDARY_PACKET" if top_share>0.30 else "DIFFUSE_PACKET"
# step3 packet: sorted by confusion frequency desc, then page,line,a_idx; unique by (page,line,a_idx,b_idx)
seen=set(); packet=[]
for r in sorted(dis, key=lambda r:(-conf[tuple(sorted((r['a_label'],r['b_label'])))], r['page'], int(r['line']), int(r['a_idx']))):
    key=(r['page'],r['line'],r['a_idx'],r['b_idx'])
    if key in seen: continue
    seen.add(key)
    packet.append({'rank':len(packet)+1,'confusion_pair':'|'.join(sorted((r['a_label'],r['b_label']))),
      'page':r['page'],'line':r['line'],'a_idx':r['a_idx'],'a_label':r['a_label'],'a_x0':r['a_x0'],'a_x1':r['a_x1'],
      'b_idx':r['b_idx'],'b_label':r['b_label'],'b_x0':r['b_x0'],'b_x1':r['b_x1']})
step3 = "PACKET_COMPLETE" if len(packet)==len(dis) else "PACKET_INCOMPLETE"
with open(base/"packet-0726.csv","w",newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f, fieldnames=list(packet[0].keys())); w.writeheader(); w.writerows(packet)
out={'input_sha256':h,'pairs_total':len(rows),'named_pairs':len(named),'named_agree':len(agree),
 'named_disagree':len(dis),'step1':step1,'confusion_pairs':len(conf),
 'top_confusion':{'pair':'|'.join(top_pair),'n':top_n,'share':round(top_share,4)},
 'confusion_top10':[{'pair':'|'.join(k),'n':v,'share':round(v/len(dis),4)} for k,v in conf.most_common(10)],
 'pages':dict(sorted(pages.items())),'step2':step2,'packet_rows':len(packet),'step3':step3}
(base/"packet-0726.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
