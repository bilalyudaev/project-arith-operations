"""Python model of project 2; only standard library, no Office or pip."""
from dataclasses import dataclass
import random

@dataclass(frozen=True)
class BitwiseNumber:
    id: str
    value: int
    base: int
    bit_length: int
    overflow: bool = False
    @property
    def weights(self):
        return [self.base**i for i in range(self.bit_length-1,-1,-1)]
    @property
    def repr(self):
        a=abs(self.value); out=''
        while a:
            a,d=divmod(a,self.base); out=str(d)+out
        return ('-' if self.value<0 else '')+(out or '0').zfill(self.bit_length)

def digits(a,k):
    a=abs(a); r=1
    while a>=k: a//=k; r+=1
    return r

def make(id,n,k,r=None,overflow=False):
    return BitwiseNumber(id,n,k,digits(n,k) if r is None else r,overflow)

class ArithmeticEngine:
    @staticmethod
    def compute(a,b,op,bases,ids):
        x,y=a.value,b.value; w=max(a.bit_length,b.bit_length); k=bases[0]; s=0; en=0; ed=1; rem=None
        if op=='ADD': raw=x+y
        elif op=='SUB': raw=x-y
        elif op in ('MUL','MUL_R'): raw=x*y
        elif op in ('DIV','DIV_R'):
            if y==0: raise ZeroDivisionError
            q=abs(x)//abs(y); raw=-q if (x<0)!=(y<0) else q
            if op=='DIV_R':
                rem=x-y*raw
                if rem<0: rem+=abs(y); raw-=1 if y>0 else -1
            else: en=abs(x-y*raw); ed=abs(y)
        else: raise ValueError(op)
        val=raw
        if op=='MUL_R':
            s=max(0,digits(raw,k)-w); u=k**s; q,t=divmod(abs(raw),u)
            if 2*t>=u:q+=1
            val=(-1 if raw<0 else 1)*q*u; en=abs(val-raw)
        out=[make(ids[0],val,k,overflow=abs(raw)>=k**w)]
        if rem is not None:out.append(make(ids[1],rem,bases[1],overflow=rem>=bases[1]**w))
        return out,dict(W=w,raw=raw,scale=s,errorNum=en,errorDen=ed)

class TieredModel:
    def __init__(self,rng=None):self.rng=rng or random.Random()
    def generate(self):
        R=self.rng
        for _ in range(1000):
            m=R.randint(2,3); inputs=[]
            for j in range(R.randint(3,4)):
                k=R.randint(2,10);r=R.randint(2,3);n=R.randint(-(k**r-1),k**r-1);inputs.append(make(f'y0.{j}',n,k,r))
            prev=inputs;levels=[];valid=True
            for i in range(1,m+1):
                l=R.randint(3,4); mandatory=R.randrange(l-1); steps=[];results=[]
                for j in range(l-1):
                    op='DIV_R' if j==mandatory else R.choice(['ADD','SUB','MUL','MUL_R','DIV'])
                    eligible=[n for n in prev if not op.startswith('DIV') or n.value!=0]
                    if not eligible:valid=False;break
                    b=R.choice(eligible); a=R.choice([n for n in prev if n.id!=b.id]); bases=[R.randint(2,10) for _ in range(2 if op=='DIV_R' else 1)];ids=[f'y{i}.{len(results)+t}' for t in range(len(bases))]
                    steps.append(dict(op=op,a=a.id,b=b.id,bases=bases,ids=ids));results.extend(ArithmeticEngine.compute(a,b,op,bases,ids)[0])
                if not valid:break
                levels.append(dict(i=i,l=l,steps=steps));prev=results
            if valid:return dict(inputs=inputs,levels=levels)
        raise RuntimeError('No valid graph')
    @staticmethod
    def evaluate(graph):
        nodes={n.id:n for n in graph['inputs']};rows=[];final=[]
        for level in graph['levels']:
            final=[]
            for step in level['steps']:
                out,meta=ArithmeticEngine.compute(nodes[step['a']],nodes[step['b']],step['op'],step['bases'],step['ids']);nodes.update((n.id,n) for n in out);final.extend(out);rows.append((step,out,meta))
        return final,rows

if __name__=='__main__':
    g=TieredModel().generate(); final,rows=TieredModel.evaluate(g)
    for n in g['inputs']:print(n.id,n.repr,'base',n.base,'r',n.bit_length)
    for step,out,meta in rows:print(step['op'],step['a'],step['b'],'->',[(n.id,n.repr,n.base,n.bit_length) for n in out],meta)
    print('Final:',[(n.id,n.repr) for n in final])
