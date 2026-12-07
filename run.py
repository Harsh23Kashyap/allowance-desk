"""Exact finite shared-allowance admission study. No cloud operations."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import json, math
P=Path(__file__).resolve().parent

def pair(x):return [x.numerator,x.denominator]
def bill(r,g,s):
    return max(F(r)-s['allowance_requests'],0)*F(s['request_usd'])+max(F(g)-s['allowance_gbs'],0)*F(s['gbs_usd'])
def incremental(n,br,bg,g,s):return bill(br+n,bg+n*g,s)-bill(br,bg,s)
def limit(fn,budget,cap):
    lo,hi=0,cap
    while lo<hi:
        mid=(lo+hi+1)//2
        if fn(mid)<=budget:lo=mid
        else:hi=mid-1
    return lo

def study(s):
    rows=[];cap=s['cap_requests'];pr=F(s['request_usd']);pg=F(s['gbs_usd'])
    for duration,rb,gb,b in product(s['durations'],s['request_background'],s['compute_background'],s['budgets_usd']):
        ms=math.ceil(F(duration['reported_ms']));g=F(ms*s['memory_mib'],1000*1024);budget=F(b)
        functions={'optimistic':lambda n:incremental(n,rb[0],gb[0],g,s),'robust':lambda n:incremental(n,rb[1],gb[1],g,s),'gross':lambda n:n*(pr+g*pg)}
        plans={}
        for name,fn in functions.items():
            n=limit(fn,budget,cap);corners=[dict(background_requests=r,background_gbs=c,charge=pair(incremental(n,r,c,g,s))) for r,c in product(rb,gb)]
            worst=incremental(n,rb[1],gb[1],g,s)
            plans[name]=dict(requests=n,planning_charge=pair(fn(n)),next_integer_charge=pair(fn(n+1)),cap_binds=n==cap,corners=corners,worst_charge=pair(worst),over_budget=worst>budget,overspend=pair(max(worst-budget,0)))
        rows.append(dict(id=len(rows)+1,duration_id=duration['id'],reported_ms=duration['reported_ms'],constant_ms=ms,gbs_per_request=pair(g),background_requests=rb,background_gbs=gb,budget_usd=b,plans=plans))
    n=s['paper_requests_ceiling'];base=incremental(n,0,0,F(1,8),s)
    baseline=dict(integer_requests=n,modeled_charge=pair(base),with_vps=pair(base+F(s['paper_vps_usd'])),rounded_charge=f'{float(base):.2f}',rounded_with_vps=f'{float(base+F(s["paper_vps_usd"])):.2f}')
    return dict(scope=s['scope'],baseline=baseline,cases=rows)

if __name__=='__main__':
    s=json.loads((P/'inputs.json').read_text());out=study(s);folder=P/'results';folder.mkdir(exist_ok=True)
    (folder/'study.json').write_text(json.dumps(out,indent=2)+'\n')
    rows=out['cases'];summary=dict(cases=len(rows),plans=len(rows)*3,corners=len(rows)*12,baseline=out['baseline'],unsafe={k:sum(r['plans'][k]['over_budget'] for r in rows) for k in ['optimistic','robust','gross']},maximum_optimistic_overspend=pair(max(F(*r['plans']['optimistic']['overspend']) for r in rows)),robust_admits_more_than_gross=sum(r['plans']['robust']['requests']>r['plans']['gross']['requests'] for r in rows),capped={k:sum(r['plans'][k]['cap_binds'] for r in rows) for k in ['optimistic','robust','gross']})
    (folder/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
