1. OPEN [goal]: Decide the true projected (14,7)+XT instance on each K15 template, or delimit the exact complete-cover requirement and certified pinned exclusions — problem.md
2. PROVED: The separate ladder encoder avoids A1's truncated-arm over-constraint and its recorded T (14,7) CNF is reproduced byte-identically — notes.md#2
3. PROVED [case]: All 12 (14,k)+XT rungs k<=6 are SAT on both templates: an independent definition-only checker accepts every witness, including every pair colour and triangle — notes.md#4
4. PROVED [case]: The exact-domain pinned continuation cubes small_T and small_U at (14,7) are UNSAT: both CNFs and fresh DRAT proofs were regenerated and replayed here to s VERIFIED with 0 RAT lemmas — notes.md#6
5. CHECK #4 [compute]: PASS coordinator recomputed 12 witnesses, 240 lex-comparator assignments, both exact domains and both small DRAT certificates — notes.md#6
6. PROVED: The complete deficiency-profile split has exactly 1,527 automorphism orbits on T and 327 on U: independently checked group closure, coloured-template invariance and canonical enumeration of all 3,003 profiles, with 12/12 calibrated pins — notes.md#7
7. CHECK #6 [compute]: PASS coordinator reran aut.py and calibration, independently recomputed canonical orbit classes and read the raw timeout logs — notes.md#7
8. PROVED: At (14,7) removing either T or XT leaves satisfiable instances on both templates, and the degree/coverage-strengthened T instance without both is also SAT: seven stored models satisfy all clauses and all six subset inclusions were checked, while each decoded word set is joint pair-stage UNSAT — notes.md#8
9. CHECK #8 [compute]: PASS coordinator evaluated all clauses in seven stored models, checked six literal subset inclusions, repeated seven independent pair-stage UNSAT checks and a third 12-witness checker — notes.md#8
10. PROVED [case]: (14,7)+XT is SAT on T: a full unpinned model satisfies all 33,597 baseline clauses, passes the coordinator's independent definition audit and a fresh independent pair-stage solve, and also meets optional E1/E2/E3 — notes.md#9
11. CHECK #10 [compute]: PASS coordinator independently evaluated the raw DIMACS model against every clause and checked the witness definitionally, plus the original pair-stage solver — notes.md#9
12. PROVED: Cross-cap family E7 is sound and genuine: every cross-f set has only two remaining same-arm colours, hence at most five vertices by R(3,3)=6; no violation occurs on the new T k=7 model (maximum exactly five) or any of the 12 prior witnesses — notes.md#11
- checkpoint after #12: progress
