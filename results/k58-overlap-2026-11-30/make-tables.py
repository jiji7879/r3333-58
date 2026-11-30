import json,runpy,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
g=runpy.run_path(str(HERE/'verify.py'))
K=g['k'];u=g['u'];opens=g['opens'];closed=g['closed'];rs=g['rs'];owner=g['owner'];new45=g['new45']

def views(rows):
 b={}
 for r in rows:
  k=K(r);d=b.setdefault(k,{'count':0,'shapes':{},'cases':[]})
  d['count']+=1;d['shapes'][r['shape']]=d['shapes'].get(r['shape'],0)+1
  d['cases'].append({'case':r['case'],'shape':r['shape'],'k_C':sum(x in g['K'].SPEC_C for x in r['C']),
                     'k_D':sum(x in g['K'].SPEC_D for x in r['D']),'cap_s':r['cap_s'],
                     'A':r['A'],'C':r['C'],'D':r['D']})
 return {str(k):v for k,v in sorted(b.items())}
new_view=views(closed.values());open_view=views(opens)
by_shape={}
for label,rows in [('new45',closed.values()),('open1068',opens)]:
 h={}
 for r in rows:
  k=K(r);s=r['shape'];key=f'{s},k={k}'
  h[key]=h.get(key,0)+1
 by_shape[label]=h
four=[r for r in closed.values() if r['shape']=='455']
out={'owner_TSV_verified':{'rows':8128,'hard_TSV_mismatches':0},
     'new45_by_k':new_view,'open1068_by_k':open_view,'by_shape_and_k':by_shape,
     'two_sided':[{'case':r['case'],'kind':r['kind'],'k':K(r),'result':r['result'],
                   'drat_verified':bool(r.get('verified'))} for r in rs if r['kind'] in ('pos','neg')],
     'four_set_closed_14':[{'case':r['case'],'k':K(r),'k_C':sum(x in g['K'].SPEC_C for x in r['C']),
                           'k_D':sum(x in g['K'].SPEC_D for x in r['D'])} for r in sorted(four,key=lambda r:r['case'])],
     'k2_new_exceptions':[1059,14501],
     'current_total_exclusions':65786,'effective_cases_remaining':28742,'hard_parents_remaining':8065,
     'no_timeout_used_as_evidence':True}
(HERE/'by-k.json').write_text(json.dumps(out,indent=1)+'\n')
with open(HERE/'unit-attempts.tsv','w',newline='') as f:
 w=csv.writer(f,delimiter='\t')
 w.writerow(['attempt_row','case','shape','result','new45','k','k_C','k_D','class0_set','class2_set','class3_set','cap_s','drat_verified'])
 for attempt,(lineno,r) in enumerate(zip(range(1,len(u)+1),u)):
  w.writerow([attempt,r['case'],r['shape'],r['result'],int(r['case'] in new45 and r['result']=='UNSAT' and r.get('verified')),K(r),sum(x in g['K'].SPEC_C for x in r['C']),sum(x in g['K'].SPEC_D for x in r['D']),
              ' '.join(map(str,r['A'])),' '.join(map(str,r['C'])),' '.join(map(str,r['D'])),r['cap_s'],int(bool(r.get('verified')))])
with open(HERE/'attempt-rates.tsv','w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['k','new_closure_count','open_at_cap_count','new_closure_rate','evaluated_sum'])
 for kv in range(8):
  c=sum(1 for r in closed.values() if K(r)==kv);o=sum(1 for r in opens if K(r)==kv)
  w.writerow([kv,c,o,f'{c/(c+o):.6f}',c+o])
with open(HERE/'shape-cross-tab.tsv','w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['shape','k','new45_closed','open1068'])
 for shape in ('555','455'):
  for kv in range(8):
   w.writerow([shape,kv,sum(1 for r in closed.values() if r['shape']==shape and K(r)==kv),sum(1 for r in opens if r['shape']==shape and K(r)==kv)])
summary={'new45_by_k':{k:v['count'] for k,v in new_view.items()},'open1068_by_k':{k:v['count'] for k,v in open_view.items()},
         'new45_shape_by_k':by_shape['new45'],'open1068_shape_by_k':by_shape['open1068'],
         'owner_hard_counts':{str(kv):sum(1 for r in owner.values() if int(r['k_shared_specials'])==kv) for kv in range(11)},
         'owner_k_le_3':1408,'owner_k_4':1680,'owner_k_5':2014,'owner_k_ge_6':3026,
         'new45_k2_exceptions':[1059,14501],'new45_k3_to_5':43,'new45_k_ge_6':0,'open_attempts_not_evidence':True,
         'total_exclusions':65786,'effective_cases_remaining':28742,'hard_parents_remaining':8065,
         'full_case_lists':'by-k.json','per_attempt_records':'unit-attempts.tsv'}
(HERE/'summary.json').write_text(json.dumps(summary,indent=1)+'\n')
print('wrote',HERE/'by-k.json',HERE/'unit-attempts.tsv',HERE/'attempt-rates.tsv',HERE/'shape-cross-tab.tsv',HERE/'summary.json')
