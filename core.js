/* Project 2 — pure arithmetic and graph generation, no browser dependencies. */
'use strict';
const Core = (() => {
  const abs = n => n < 0n ? -n : n;
  const pow = (k,r) => BigInt(k)**BigInt(r);
  function digits(n,k) { let a=abs(n), r=1; while(a>=BigInt(k)){a/=BigInt(k);r++;} return r; }
  function encode(n,k,r=digits(n,k)) {
    let a=abs(n), s=''; do {s=String(a%BigInt(k))+s;a/=BigInt(k);}while(a);
    return (n<0n?'-':'')+s.padStart(r,'0');
  }
  function decode(s,k){s=String(s).trim();if(!/^[+-]?\d+$/.test(s)||s.length>150)throw Error('Введите целое число в указанной системе.');let n=0n;for(const c of s.replace(/^[+-]/,'')){if(Number(c)>=k)throw Error('Недопустимая цифра для основания '+k);n=n*BigInt(k)+BigInt(c);}return s[0]==='-'?-n:n;}
  function number(id,n,k,r=digits(n,k),overflow=false){return {id,n,k,r,overflow,repr:encode(n,k,r),weights:Array.from({length:r},(_,i)=>pow(k,r-i-1))};}
  function compute(a,b,op,bases,ids){
    const W=Math.max(a.r,b.r), k=bases[0]; let raw, val, scale=0, errorNum=0n,errorDen=1n,rem=null;
    switch(op){
      case 'ADD': raw=a.n+b.n;break;
      case 'SUB': raw=a.n-b.n;break;
      case 'MUL': case 'MUL_R': raw=a.n*b.n;break;
      case 'DIV': case 'DIV_R':
        if(b.n===0n)throw Error('Деление на ноль');
        raw=a.n/b.n;
        if(op==='DIV_R'){rem=a.n%b.n;if(rem<0n){rem+=abs(b.n);raw-=b.n>0n?1n:-1n;}}
        else {errorNum=abs(a.n-raw*b.n);errorDen=abs(b.n);}
        break;
      default:throw Error('Неизвестная операция');
    }
    val=raw;
    if(op==='MUL_R'){
      scale=Math.max(0,digits(raw,k)-W);const u=pow(k,scale);
      let q=abs(raw)/u; if(2n*(abs(raw)%u)>=u)q++;
      val=(raw<0n?-1n:1n)*q*u;errorNum=abs(val-raw);
    }
    const outputs=[number(ids[0],val,k,digits(val,k),abs(raw)>=pow(k,W))];
    if(rem!==null) outputs.push(number(ids[1],rem,bases[1],digits(rem,bases[1]),abs(rem)>=pow(bases[1],W)));
    return {outputs,W,raw,scale,errorNum,errorDen};
  }
  const modes=['ADD','SUB','MUL','MUL_R','DIV'];
  const rand=(lo,hi,rng)=>lo+Math.floor(rng()*(hi-lo+1));
  function generate(rng=Math.random){
    for(let attempt=0;attempt<1000;attempt++){
      const m=rand(2,3,rng), l0=rand(3,4,rng), inputs=[];
      for(let j=0;j<l0;j++){const k=rand(2,10,rng),r=rand(2,3,rng),max=Number(pow(k,r)-1n);inputs.push(number('y0.'+j,BigInt(rand(-max,max,rng)),k,r));}
      let prev=inputs, levels=[], valid=true;
      for(let i=1;i<=m;i++){
        const l=rand(3,4,rng), mandatory=rand(0,l-2,rng), steps=[], results=[];
        for(let j=0;j<l-1;j++){
          // Exactly one two-output operation gives l outputs from l-1 operations.
          const op=j===mandatory?'DIV_R':modes[rand(0,modes.length-1,rng)];
          const div=op==='DIV'||op==='DIV_R';
          const eligible=prev.filter(x=>!div||x.n!==0n);
          if(!eligible.length){valid=false;break;}
          const b=eligible[rand(0,eligible.length-1,rng)], pool=prev.filter(x=>x.id!==b.id),a=pool[rand(0,pool.length-1,rng)];
          const bases=Array.from({length:op==='DIV_R'?2:1},()=>rand(2,10,rng));
          const ids=bases.map((_,t)=>'y'+i+'.'+(results.length+t));
          const step={op,a:a.id,b:b.id,bases,ids};
          const res=compute(a,b,op,bases,ids);results.push(...res.outputs);steps.push(step);
        }
        if(!valid)break; levels.push({i,l,steps});prev=results;
      }
      if(valid)return {inputs,levels};
    }
    throw Error('Не удалось сформировать допустимый граф. Повторите генерацию.');
  }
  function evaluate(graph){const nodes=new Map(graph.inputs.map(x=>[x.id,x])), rows=[], all=[...graph.inputs];let final=[];
    for(const level of graph.levels){final=[];for(const step of level.steps){const a=nodes.get(step.a),b=nodes.get(step.b),res=compute(a,b,step.op,step.bases,step.ids);rows.push({...step,i:level.i,...res});for(const n of res.outputs){nodes.set(n.id,n);all.push(n);final.push(n);}}}
    return {rows,all,final};}
  function assess(n,answer){try{return decode(answer.value,n.k)===n.n && /^\d+$/.test(answer.r.trim()) && Number(answer.r)===n.r && answer.weights.trim().split(/[\s,;→]+/).length===n.r && answer.weights.trim().split(/[\s,;→]+/).every((v,i)=>/^\d+$/.test(v)&&BigInt(v)===n.weights[i]) && answer.overflow===String(Number(n.overflow));}catch{return false;}}
  return {abs,pow,digits,encode,decode,number,compute,generate,evaluate,assess};
})();
if(typeof module!=='undefined')module.exports=Core;
