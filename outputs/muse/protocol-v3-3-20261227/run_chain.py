#!/usr/bin/env python3
"""v3.3 synthetic chain per LOCK.md. Writes results.json deterministically."""
import csv, hashlib, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work')
PY = sys.executable
NAMES = ['c','9','o','8','4','a','H','2','w','u','d']

def run(args, cwd=HERE):
    p = subprocess.run([PY]+args, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

def write_csv(path, header, rows):
    with open(path,'w',newline='') as f:
        w=csv.writer(f); w.writerow(header); w.writerows(rows)

def main():
    if os.path.isdir(WORK): shutil.rmtree(WORK)
    os.makedirs(WORK)
    res = {}
    # 1 diffs
    import difflib
    for name in ('heldout_strips.py','heldout_stats.py'):
        old = open(os.path.join(HERE,'..','guard-audit-v32','inputs',name)).read().splitlines()
        new = open(os.path.join(HERE,name)).read().splitlines()
        d = [l for l in difflib.unified_diff(old,new,lineterm='') if l[:1] in '+-' and l[:3] not in ('+++','---')]
        res[name] = {'sha256_new': sha(os.path.join(HERE,name)),
                     'diff_lines': d}
    # 2 strips synthetic
    from PIL import Image
    img = Image.new('L',(1000,400),200)
    for nm in ('pA.jpg','pA_full.jpg'):
        img.save(os.path.join(WORK,nm))
    boxes = os.path.join(WORK,'boxes.csv')
    write_csv(boxes,['page','line','ytop','ybot','x0','x1'],
              [['pA',0,50,150,200,800],['pB',0,50,150,200,800]])
    strips = {}
    for nm in ('pA.jpg','pA_full.jpg'):
        out = os.path.join(WORK,'out_'+nm)
        rc,so,se = run(['heldout_strips.py',boxes,os.path.join(WORK,nm),out])
        strips[nm] = {'exit':rc,'files':sorted(os.listdir(out)) if os.path.isdir(out) else [],
                      'stdout_tail':so.strip().splitlines()[-1] if so.strip() else ''}
    cboxes = os.path.join(WORK,'boxes_corrupt.csv')
    write_csv(cboxes,['page','line','ytop','ybot','x0','x1'],[['pA',0,50,9999,200,2000]])
    out = os.path.join(WORK,'out_corrupt')
    rc,so,se = run(['heldout_strips.py',cboxes,os.path.join(WORK,'pA.jpg'),out])
    strips['corrupt'] = {'exit':rc,'files':sorted(os.listdir(out)) if os.path.isdir(out) else []}
    strips['verdict'] = ('STRIPS_OK' if strips['pA.jpg']['files']==['pA_L0.png']
        and strips['pA_full.jpg']['files']==['pA_L0.png']
        and strips['corrupt']['exit']!=0 and not strips['corrupt']['files']
        else 'STRIPS_NOT_READY_AS_IS')
    res['strips'] = strips
    # 3 stats synthetic
    manual = os.path.join(WORK,'manual.csv'); rows=[]; i=0
    # 50 lines / 7 pages, 2132 rows: 32 lines of 43 + 18 lines of 42 = 2132
    counts=[43]*32+[42]*18
    for li,c in enumerate(counts):
        page='r%d'%(li%7)
        for idx in range(c):
            rows.append([page,li//7,idx,NAMES[i%11],200+idx*40,230+idx*40,'c']); i+=1
    write_csv(manual,['page','line','idx','label','x0','x1','conf'],rows)
    def stats_case(name, pages_lines):
        d=os.path.join(WORK,name); os.makedirs(d)
        write_csv(os.path.join(d,'boxes.csv'),['page','line','ytop','ybot','x0','x1'],
                  [[p,l,50,150,200,2350] for p,l in pages_lines])
        lrows=[]
        for p,l in pages_lines:
            for idx in range(2):
                lrows.append([p,l,idx,'c',200+idx*60,250+idx*60,'c'])
        write_csv(os.path.join(d,'letters.csv'),['page','line','idx','label','x0','x1','conf'],lrows)
        write_csv(os.path.join(d,'new-shapes.csv'),['name','page','line','idx','x0','x1','description'],[])
        rc,so,se=run([os.path.join(HERE,'heldout_stats.py'),'letters.csv',manual,'new-shapes.csv','boxes.csv'],cwd=d)
        rj=json.load(open(os.path.join(d,'results.json')))
        return {'exit':rc,'gate':rj.get('gate'),'n':rj.get('n_letters_new'),
                'failures':rj.get('failures',[]),'has_V1':'V1' in rj}
    valid=[(p,l) for p in ('pA','pB','pC','pD') for l in range(5)]
    res['stats']={
      'valid':stats_case('stats_valid',valid),
      'g0_19':stats_case('stats_19',valid[:19]),
      'g0_dup':stats_case('stats_dup',valid[:19]+[valid[0]]),
      'g0_5pages':stats_case('stats_5p',[(p,l) for p in ('pA','pB','pC','pD','pE') for l in range(4)]),
    }
    s=res['stats']
    s['verdict']=('STATS_OK' if s['valid']['gate']=='PASS' and s['valid']['n']==40
        and all(s[k]['exit']==2 and any(f.startswith('G0') for f in s[k]['failures']) and not s[k]['has_V1']
                for k in ('g0_19','g0_dup','g0_5pages')) else 'STATS_FAIL')
    # 4 reader compare
    A=os.path.join(WORK,'readerA.csv'); B=os.path.join(WORK,'readerB.csv')
    write_csv(A,['page','line','idx','x0','x1','label'],
              [['pA',0,0,200,260,'c'],['pA',0,1,260,320,'9'],['pA',0,2,320,380,'o']])
    write_csv(B,['page','line','idx','x0','x1','label'],
              [['pA',0,0,200,262,'c'],['pA',0,1,262,322,'8'],['pA',0,2,322,380,'o'],['pA',0,3,380,430,'d']])
    rc,so,se=run(['reader_compare.py',A,B,'10']); known=json.loads(so)
    rc2,so2,se2=run(['reader_compare.py',A,A,'10']); ident=json.loads(so2)
    ok=(known['boundaries_matched']==2 and known['boundary_success_rate']==0.8
        and known['label_pairs']==3 and known['label_agree']==2
        and abs(known['label_success_rate']-2/3)<1e-12
        and abs(known['success_rate']-4/7)<1e-12
        and ident['boundary_success_rate']==1.0 and ident['label_success_rate']==1.0
        and ident['success_rate']==1.0)
    res['reader_compare']={'known':known,'identical_success_rate':ident['success_rate'],
                           'verdict':'READER_COMPARE_OK' if ok else 'READER_COMPARE_FAIL'}
    # 5 seed pin synthetic
    seed=os.path.join(WORK,'seed.txt'); src=os.path.join(WORK,'seed-source.txt')
    open(seed,'wb').write('نص صناعي للاختبار'.encode('utf-8'))
    open(src,'w').write('seq=9999\nchannel=Pachat\nauthor=Nora\n')
    rc_ok,so_ok,_=run(['seed_pin.py',seed,src])
    empty=os.path.join(WORK,'seed-empty.txt'); open(empty,'wb').write(b'')
    rc_empty,_,_=run(['seed_pin.py',empty,src])
    badsrc=os.path.join(WORK,'seed-source-bad.txt'); open(badsrc,'w').write('channel=Pachat\nauthor=Nora\n')
    rc_bad,_,_=run(['seed_pin.py',seed,badsrc])
    res['seed_pin']={'ok_exit':rc_ok,'ok_stdout':so_ok.strip().splitlines(),
                     'empty_exit':rc_empty,'bad_source_exit':rc_bad,
                     'verdict':'SEED_PIN_OK' if (rc_ok==0 and rc_empty!=0 and rc_bad!=0) else 'SEED_PIN_FAIL'}
    res['overall']=('V33_READY' if strips['verdict']=='STRIPS_OK' and s['verdict']=='STATS_OK'
        and res['reader_compare']['verdict']=='READER_COMPARE_OK'
        and res['seed_pin']['verdict']=='SEED_PIN_OK' else 'V33_NOT_READY_AS_IS')
    with open(os.path.join(HERE,'results.json'),'w') as f:
        json.dump(res,f,ensure_ascii=False,indent=1,sort_keys=True); f.write('\n')
    print(res['overall'], strips['verdict'], s['verdict'],
          res['reader_compare']['verdict'], res['seed_pin']['verdict'])
    return 0
if __name__=='__main__':
    sys.exit(main())
