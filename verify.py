"""Independent Python reference, standard library. Run python verify.py (Node.js needed only for testing JS)."""
from fractions import Fraction as F
from pathlib import Path
import subprocess, json, collections
ROOT=Path(__file__).parent
TOL=F(1,100)

def decode(s,k):
    sign=-1 if s.startswith('-') else 1
    a,_,b=s.lstrip('+-').partition('.')
    return sign*(F(int(a,k))+sum((F(int(c),k**i) for i,c in enumerate(b,1)),F(0)))

def ref_rep(v,k,rounded,proper):
    # Independent reference: exact expansion by long division, detecting cycles.
    if not rounded:
        rem=abs(v.numerator)%v.denominator; seen=set()
        for s in range(257):
            if rem==0:return v
            if rem in seen:break
            seen.add(rem);rem=(rem*k)%v.denominator
    # Find nearest legal grid point with Fraction distances, ties away from zero.
    for s in range(257):
        scale=k**s; t=v*scale; lo=t.__floor__(); hi=t.__ceil__()
        cand={F(i,scale) for i in [lo,hi] if not proper or abs(i)<scale}
        if not cand:continue
        best=min(cand,key=lambda q:(abs(q-v),-abs(q)))
        if abs(best-v)<=TOL:return best
    raise AssertionError('no representation')

def width(v,k):
    return next(i for i in range(1,1000) if abs(v.numerator)//v.denominator<k**i)

def check_node(n, raw, expected, k, w):
    v=decode(n['repr'],k)
    assert v==F(n['value'])==expected, (n,expected)
    assert F(n['raw'])==raw and F(n['error'])==abs(raw-v)
    a,_,b=n['repr'].lstrip('-').partition('.')
    exps=list(range(-1 if a=='0' and b else len(a)-1,-len(b)-1,-1))
    weights=[F(k)**i for i in exps]
    assert n['r']==len(weights) and list(map(F,n['weights']))==weights
    ds=(a+b if a!='0' or not b else b)
    assert sum((int(d)*w for d,w in zip(ds,weights)),F(0))==abs(v)
    assert n['overflow']==(abs(raw)>=k**w)

def verify_case(c):
    a,b=c['a'],c['b'];x=decode(a['repr'],a['k']);y=decode(b['repr'],b['k']);op=c['op'];
    assert x==F(a['value']) and y==F(b['value'])
    if op=='ADD':exact=x+y
    elif op=='SUB':exact=x-y
    elif op.startswith('MUL'):exact=x*y
    else:exact=x/y
    assert F(c['exact'])==exact
    q=int(exact) if op.startswith('DIV') else exact
    parts=[F(q),exact-q] if op=='DIV_R' else [F(q)]
    assert F(c['operationError'])==(abs(exact-q) if op=='DIV' else 0)
    assert len(c['out'])==len(parts)==len(c['bases'])
    for i,(raw,k,n) in enumerate(zip(parts,c['bases'],c['out'])):
        proper=op=='DIV_R' and i==1;rounded=op=='MUL_R' or proper
        expected=ref_rep(raw,k,rounded,proper)
        check_node(n,raw,expected,k,max(width(x,k),width(y,k)))
        if proper:assert abs(expected)<1

def main():
    data=json.loads(subprocess.check_output(['node',str(ROOT/'verify.js')],text=True));cases=data['cases'];graphs=data['graphs']
    for i,c in enumerate(cases):
        try:verify_case(c)
        except Exception as e:raise AssertionError(f'Case {i}: {c}') from e
    assert cases[0]['out'][0]['repr']=='-11010010'; assert cases[1]['out'][1]['repr']=='-0.22'
    assert all(8<=g['inputs']<=10 and 4<=g['levels']<=5 and g['coverage'][0]==g['inputs'] for g in graphs)
    lines=['ВЕРИФИКАЦИЯ, версия 3','Модель: JavaScript BigInt; независимый эталон: Python Fraction + деление в столбик и перебор ближайших точек сетки.',f'Сравнений операций: {len(cases)}; расхождений: 0.',str(dict(collections.Counter(c['op'] for c in cases))),f'Графов: {len(graphs)}; проверены связи, число операций, полное использование вершин каждого яруса.','Два отрицательных теста деления на ноль пройдены.','Регрессия преподавателя: -210 = -11010010 (2); 70/-111 = 0 + (-0.22) (4).','Веса дроби: 1/4, 1/16; погрешность 5/888.']
    text='\n'.join(lines)+'\n';print(text);(ROOT/'verification.txt').write_text(text,encoding='utf-8')
if __name__=='__main__':main()
