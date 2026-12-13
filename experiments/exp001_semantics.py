"""Six normalized W3C RDF 1.1 entailment fixtures; offline fixed-fragment checks.
Not a complete RDFS reasoner or an AI learning experiment. W3C test attribution:
https://w3c.github.io/rdf-tests/rdf/rdf11/rdf-mt/ (W3C Test Suite/BSD licenses).
Local symbols are manual one-to-one URI abbreviations within each case.
"""
import json
import sqlite3
from pathlib import Path

ROOT = 'https://github.com/w3c/rdf-tests/blob/main/rdf/rdf11/rdf-mt/'
T, C, P, D, R = 'type', 'subClass', 'subProperty', 'domain', 'range'
SCHEMA = {C, P, D, R}
# Expected labels concern whole conclusion graphs, not truth/falsity of each statement.
CASES = [
 ('subproperty-domain-range', 'rdfs-subPropertyOf-semantics/test001.nt', 'rdfs-subPropertyOf-semantics/test002.nt', True,
  [('bar',T,'Property'),('bas',P,'bar'),('bar',D,'Domain1'),('bas',D,'Domain2'),('bar',R,'Range1'),('bas',R,'Range2'),('baz1','bas','baz2')],
  [('baz1',T,'Domain1'),('baz1',T,'Domain2'),('baz2',T,'Range1'),('baz2',T,'Range2')]),
 ('range-intensional', 'rdfs-domain-and-range/premises005.ttl','rdfs-domain-and-range/nonconclusions005.ttl',False,
  [('A',T,'Class'),('A',C,'B'),('B',T,'Class'),('prop',T,'Property'),('prop',R,'A')], [('B',T,'Class'),('prop',T,'Property'),('prop',R,'B')]),
 ('domain-intensional','rdfs-domain-and-range/premises006.ttl','rdfs-domain-and-range/nonconclusions006.ttl',False,
  [('A',T,'Class'),('A',C,'B'),('B',T,'Class'),('prop',T,'Property'),('prop',D,'A')], [('B',T,'Class'),('prop',T,'Property'),('prop',D,'B')]),
 ('subclass-cycle','rdfs-no-cycles-in-subClassOf/test001.ttl','rdfs-no-cycles-in-subClassOf/test001.nt',True,
  [('A',C,'B'),('B',C,'A'),('X',C,'X')], [('A',C,'B'),('B',C,'A'),('X',C,'X')]),
 ('subproperty-cycle','rdfs-no-cycles-in-subPropertyOf/test001.ttl','rdfs-no-cycles-in-subPropertyOf/test001.nt',True,
  [('A',P,'B'),('B',P,'A'),('X',P,'X')], [('A',P,'B'),('B',P,'A'),('X',P,'X')]),
 ('subclass-intensional','horst-01/test001.ttl','horst-01/test002.ttl',False,
  [('x',T,'Class'),(T,D,'y')], [('x',C,'y')]),
]
# Fixed selected RDFS rules: transitivity, subproperty application, type propagation, domain/range.
def sets_engine(graph, extension=False):
    g=set(graph)
    for _ in range(256):
        new=set(g)
        for a,p,b in g:
            for x,q,y in g:
                if p==q and p in (C,P) and b==x: new.add((a,p,y))
                if q==P and p==x: new.add((a,y,b))
                if p==T and q==C and b==x: new.add((a,T,y))
                if q==D and p==x: new.add((a,T,y))
                if q==R and p==x: new.add((b,T,y))
                if extension and p in (D,R) and q==C and b==x: new.add((a,p,y))
        if new==g: return g
        g=new
    raise RuntimeError('fixed fragment bound exceeded')

def sql_engine(graph, extension=False):
    # Separate relational join implementation. SQL is fixed, never supplied by a note.
    con=sqlite3.connect(':memory:')
    try:
        con.execute('CREATE TABLE g(s TEXT,p TEXT,o TEXT,PRIMARY KEY(s,p,o))')
        con.executemany('INSERT OR IGNORE INTO g VALUES(?,?,?)',graph)
        clauses=[
            "SELECT a.s,a.p,b.o FROM g a JOIN g b ON a.o=b.s AND a.p=b.p WHERE a.p IN ('subClass','subProperty')",
            "SELECT a.s,b.o,a.o FROM g a JOIN g b ON a.p=b.s WHERE b.p='subProperty'",
            "SELECT a.s,'type',b.o FROM g a JOIN g b ON a.o=b.s WHERE a.p='type' AND b.p='subClass'",
            "SELECT a.s,'type',b.o FROM g a JOIN g b ON a.p=b.s WHERE b.p='domain'",
            "SELECT a.o,'type',b.o FROM g a JOIN g b ON a.p=b.s WHERE b.p='range'",
        ]
        if extension: clauses.append("SELECT a.s,a.p,b.o FROM g a JOIN g b ON a.o=b.s WHERE a.p IN ('domain','range') AND b.p='subClass'")
        for _ in range(256):
            n=con.total_changes
            for clause in clauses: con.execute('INSERT OR IGNORE INTO g '+clause)
            if con.total_changes==n: return set(con.execute('SELECT s,p,o FROM g'))
        raise RuntimeError('fixed fragment bound exceeded')
    finally: con.close()

def run():
    rows=[]
    for name,source,result,gold,premise,query in CASES:
        # Dictionary + integer triples, both count toward bytes. Query is an external input.
        names=sorted({v for row in premise for v in row})
        code={v:i for i,v in enumerate(names)}
        note=json.dumps([names,[[code[v] for v in row] for row in premise]],separators=(',',':')).encode()
        dictionary, data=json.loads(note)
        intact=[tuple(dictionary[i] for i in row) for row in data]
        assert intact==premise
        conditions={'intact':(intact,False),'facts_only':([row for row in intact if row[1] not in SCHEMA],False),
                    'swapped_domain_range':([(a,{D:R,R:D}.get(p,p),b) for a,p,b in intact],False),
                    'incorrect_schema_extension':(intact,True)}
        for condition,(g,ext) in conditions.items():
            a=sets_engine(g,ext); b=sql_engine(g,ext)
            # Both engines operate on same fragment; agreement alone is insufficient.
            out_a=set(query)<=a;out_b=set(query)<=b
            rows.append(dict(case=name,source=ROOT+source,conclusion=ROOT+result,gold_entails=gold,
                             condition=condition,intact_note_bytes=len(note),set_entails=out_a,sql_entails=out_b,
                             closure_agrees=a==b,correct_set=out_a==gold,correct_sql=out_b==gold))
    summaries={c:{'n':len(r),'set_correct':sum(x['correct_set'] for x in r),'sql_correct':sum(x['correct_sql'] for x in r),'closure_agreement':sum(x['closure_agrees'] for x in r)} for c in sorted({x['condition'] for x in rows}) for r in [[x for x in rows if x['condition']==c]]}
    assert summaries['intact']['set_correct']==summaries['intact']['sql_correct']==len(CASES)
    return {'scope':'Six selected official labels, normalized fixtures; two cycle checks are trivial. Schema mismatch conditions are artificial. Not complete RDF conformance.', 'summaries':summaries,'rows':rows}

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
