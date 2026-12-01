import importlib.util,pathlib,json,hashlib
p=pathlib.Path('.ultramath/smx55p9gc/m4/build_pack.py')
s=importlib.util.spec_from_file_location('b4',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
w=p.parent;M=json.load(open(w/'manifest.json'));F=M['finite_counter_semantics']
small=[m.check_counter_family(n,k,True) for n in range(1,8) for k in range(1,n+1)]
assert small==F['small_exhaustive']
print('Exhaustive inputs over all 28 small counter families:',sum(r['all_inputs'] for r in small))
real=[m.check_counter_family(40,3,False),m.check_counter_family(40,4,False),m.check_counter_family(39,8,False),m.check_counter_family(39,9,False)]
assert real==F['real_size']
print('Real-size tested patterns:',sum(r['input_patterns'] for r in real),'below-threshold UP refutations:',sum(r['below_threshold_up_refuted'] for r in real),'canonical extensions:',sum(r['above_threshold_explicit_extensions'] for r in real))
old,new,excluded,components,singles=m.accepted_exclusions()
assert M['case'] not in excluded
print('Accepted exclusion ID unions:',len(old),len(new),'target absent:',M['case'] not in excluded)
K=m.load_encoder();nv,row=K.parse_cnf(m.ROW);case=K.case_list(row)[M['case']]
assert case==('455',(1,3,6,7),(35,36,37,38,39),(44,45,46,49,50))
shape,A,C,D=case;z=(0,)+A+C+D
assert len(z)==len(set(z))==15
units=list(K.case_pins(case))
assert units==M['unit_profile']['units_47']
assert units[:4]==[K.guard(v) for v in (17,18,19,20)]
assert m.lit(17,0) in [c[0] for c in row if len(c)==1]
base=w/M['base']['cnf']
assert m.sha(base)==M['base']['sha256']
raw=m.ROW.read_text().splitlines();h=next(i for i,s in enumerate(raw) if s.startswith('p '))
expected=f'p cnf {nv} {len(row)+47}\n'+''.join(s.strip()+'\n' for s in raw[h+1:] if s.strip())+''.join(f'{u} 0\n' for u in units)
assert base.read_text()==expected
checked=set()
for rec in M['formulas'].values():
 assert m.sha(w/rec['cnf'])==rec['sha256'];checked.add(rec['cnf'])
for b in M['branches']:
 assert b['pins']==[m.lit(17,18,b['permutation'][0]),m.lit(17,19,b['permutation'][1]),m.lit(17,20,b['permutation'][2])]
 for kind in ('plain','strong'):
  rec=b[kind];assert m.sha(w/rec['cnf'])==rec['sha256'];checked.add(rec['cnf'])
assert len(checked)==15
print('Formula files hash-checked:',len(checked),'plus exact base (16 total files), all six rainbow permutations match physical literals')
print('Semantic and formula-identity replay: PASS')
