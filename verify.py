
from fractions import Fraction
from pathlib import Path
import random,json,subprocess,shutil
from comparifpr import ArithmeticEngine, TieredModel, make
ROOT=Path(__file__).parent

def reference(a,b,op,bases):
    x,y=a.value,b.value; w=max(a.bit_length,b.bit_length); k=bases[0]; scale=0; err=Fraction(0); rem=None
    if op=='ADD':raw=x+y
    elif op=='SUB':raw=x-y
    elif op.startswith('MUL'):raw=x*y
    else:
        f=Fraction(x,y)
        if op=='DIV_R':
            raw=f.__floor__() if y>0 else f.__ceil__();rem=x-y*raw
        else:raw=int(f);err=abs(f-raw)
    value=raw
    if op=='MUL_R':
        while abs(raw)>=k**(w+scale):scale+=1
        unit=k**scale; f=Fraction(raw,unit); lo=f.__floor__();hi=f.__ceil__()
        best=min([lo,hi],key=lambda q:(abs(f-q),-abs(q)));value=best*unit;err=abs(Fraction(value-raw))
        assert 2*err<=unit
    values=[value]+([] if rem is None else [rem]); raws=[raw]+([] if rem is None else [rem]);out=[]
    for v,z,base in zip(values,raws,bases):
        r=next(i for i in range(1,1000) if abs(v)<base**i);weights=[base**i for i in reversed(range(r))];out.append(dict(n=str(v),k=base,r=r,weights=list(map(str,weights)),overflow=abs(z)>=base**w))
    return out,dict(W=w,raw=str(raw),scale=scale,error=str(err))

def check(a,b,op,bases):
    expected,meta=reference(a,b,op,bases); got,m=ArithmeticEngine.compute(a,b,op,bases,['z0','z1']);
    for g,e in zip(got,expected):
        assert dict(n=str(g.value),k=g.base,r=g.bit_length,weights=list(map(str,g.weights)),overflow=g.overflow)==e
        assert int(g.repr,g.base)==g.value
    assert len(got)==len(expected) and dict(W=m['W'],raw=str(m['raw']),scale=m['scale'],error=str(Fraction(m['errorNum'],m['errorDen'])))==meta
    return dict(a=[str(a.value),a.base,a.bit_length],b=[str(b.value),b.base,b.bit_length],op=op,bases=bases,expected=expected,meta=meta)

def main():
    rng=random.Random(2026);cases=[];modes=['ADD','SUB','MUL','MUL_R','DIV','DIV_R'];counts={o:0 for o in modes}
    for op in modes:
        for x,y in [(0,1),(1,1),(7,5),(-7,5),(7,-5),(-7,-5),(99,99),(15,1),(9,9),(5,5),(25,-1),(999,999),(0,-7),(8,3),(100,1)]:
            for k in range(2,11):
                cases.append(check(make('a',x,10),make('b',y,10),op,[k,12-k] if op=='DIV_R' else [k]));counts[op]+=1
        for _ in range(1500):
            k1,k2,k=rng.randint(2,10),rng.randint(2,10),rng.randint(2,10);r1,r2=rng.randint(1,5),rng.randint(1,5);x=rng.randint(1-k1**r1,k1**r1-1);y=rng.randint(1-k2**r2,k2**r2-1)
            if op.startswith('DIV') and not y:y=1
            cases.append(check(make('a',x,k1,r1),make('b',y,k2,r2),op,[k,rng.randint(2,10)] if op=='DIV_R' else [k]));counts[op]+=1
    for op in ['DIV','DIV_R']:
        try:ArithmeticEngine.compute(make('a',1,2),make('b',0,2),op,[2,2],['a','b'])
        except ZeroDivisionError:pass
        else:raise AssertionError('zero division')
    operations=0
    for i in range(500):
        g=TieredModel(rng).generate();final,rows=TieredModel.evaluate(g); prev={n.id:n for n in g['inputs']};
        for level in g['levels']:
            assert len(level['steps'])==level['l']-1; nxt={}
            for s in level['steps']:
                assert s['a'] in prev and s['b'] in prev and s['a']!=s['b']; check(prev[s['a']],prev[s['b']],s['op'],s['bases']);out,_=ArithmeticEngine.compute(prev[s['a']],prev[s['b']],s['op'],s['bases'],s['ids']);nxt.update((n.id,n) for n in out);operations+=1
            assert len(nxt)==level['l'];prev=nxt
        assert final==list(prev.values())
    lines=['ВЕРИФИКАЦИЯ / независимый эталон Fraction + целочисленная арифметика','Seed Python: 2026',f'Python: {len(cases)} сравнений, 0 расхождений.',str(counts),'Деление на ноль: 2 отрицательных теста, пройдены.',f'Python: 500 графов, {operations} операций проверены; 0 расхождений.']
    if shutil.which('node'):
        proc=subprocess.run(['node',str(ROOT/'verify_js.js')],input=json.dumps(cases),text=True,capture_output=True,check=True);lines.append(proc.stdout.strip())
    else:lines.append('Node.js отсутствует; JS-тест пропущен.')
    result='\n'.join(lines)+'\n';print(result);(ROOT/'verification.txt').write_text(result,encoding='utf-8')
if __name__=='__main__':main()
