"""Independent breakpoint inversion and exact certificate verification."""
from pathlib import Path
from fractions import Fraction as Q
from decimal import Decimal, ROUND_CEILING
from itertools import product
import json,hashlib,copy
P=Path(__file__).resolve().parent

def charge(n,br,bg,g,s):
    rr=max(s['allowance_requests']-br,0);rg=max(s['allowance_gbs']-bg,0)
    return Q(s['request_usd'])*max(Q(n)-rr,0)+Q(s['gbs_usd'])*max(Q(n)*g-rg,0)
def invert(budget,br,bg,g,s,gross=False):
    cap=s['cap_requests'];pr=Q(s['request_usd']);pg=Q(s['gbs_usd'])
    if gross:return min(cap,int(budget/(pr+g*pg)))
    tr=Q(max(s['allowance_requests']-br,0));tg=Q(max(s['allowance_gbs']-bg,0))/g
    edges=sorted({Q(0),Q(cap),*[x for x in [tr,tg] if 0<x<cap]})
    for start,end in zip(edges,edges[1:]):
        if charge(end,br,bg,g,s)<=budget:continue
        mid=(start+end)/2;slope=(pr if mid>tr else 0)+(g*pg if mid>tg else 0)
        assert slope>0
        return int(start+(budget-charge(start,br,bg,g,s))/slope)
    return cap

def verify(d,s):
    cases=d['cases'];specs=list(product(s['durations'],s['request_background'],s['compute_background'],s['budgets_usd']));assert len(cases)==len(specs)==135;corners=0;nulls=0
    n=s['paper_requests_ceiling'];base=charge(n,0,0,Q(1,8),s);assert Q(*d['baseline']['modeled_charge'])==base and Q(*d['baseline']['with_vps'])==base+Q(s['paper_vps_usd']);assert d['baseline']['integer_requests']==n and d['baseline']['rounded_charge']=='0.27' and d['baseline']['rounded_with_vps']=='3.41'
    for i,(r,(duration,rb,gb,b)) in enumerate(zip(cases,specs),1):
        ms=int(Decimal(duration['reported_ms']).to_integral_value(rounding=ROUND_CEILING));g=Q(ms,1000)*Q(s['memory_mib'],1024);budget=Q(b)
        assert (r['id'],r['duration_id'],r['reported_ms'],r['constant_ms'],r['background_requests'],r['background_gbs'],r['budget_usd'])==(i,duration['id'],duration['reported_ms'],ms,rb,gb,b);assert Q(*r['gbs_per_request'])==g
        assert set(r['plans'])=={'optimistic','robust','gross'}
        for name,plan in r['plans'].items():
            br,bg=(rb[0],gb[0]) if name=='optimistic' else (rb[1],gb[1]);gross=name=='gross';want=invert(budget,br,bg,g,s,gross);assert plan['requests']==want
            fn=(lambda n:n*(Q(s['request_usd'])+g*Q(s['gbs_usd']))) if gross else (lambda n:charge(n,br,bg,g,s))
            assert Q(*plan['planning_charge'])==fn(want)<=budget and Q(*plan['next_integer_charge'])==fn(want+1);assert plan['cap_binds']==(want==s['cap_requests']);assert want==s['cap_requests'] or fn(want+1)>budget
            assert len(plan['corners'])==4
            for c,(xr,xg) in zip(plan['corners'],product(rb,gb)):
                got=Q(*c['charge']);assert (c['background_requests'],c['background_gbs'])==(xr,xg);assert got==charge(want,xr,xg,g,s);assert charge(want,rb[0],gb[0],g,s)<=got<=charge(want,rb[1],gb[1],g,s);corners+=1
            worst=charge(want,rb[1],gb[1],g,s);assert Q(*plan['worst_charge'])==worst and plan['over_budget']==(worst>budget) and Q(*plan['overspend'])==max(worst-budget,0)
            if name!='optimistic':assert worst<=budget
        if rb==[0,0] and gb==[0,0]:assert r['plans']['robust']['requests']==r['plans']['optimistic']['requests'];nulls+=1
        if rb[0]>=s['allowance_requests'] and gb[0]>=s['allowance_gbs']:assert r['plans']['robust']['requests']==r['plans']['gross']['requests'];nulls+=1
    return dict(cases=len(cases),plans=3*len(cases),corner_checks=corners,null_checks=nulls)

if __name__=='__main__':
    s=json.loads((P/'inputs.json').read_text());raw=(P/'results/study.json').read_bytes();d=json.loads(raw);out=verify(d,s);rejected=[]
    for kind in ['source_input','admitted_count','corner_charge','missing_case']:
        m=copy.deepcopy(d);src=copy.deepcopy(s)
        if kind=='source_input':src['budgets_usd'][0]='0.28'
        elif kind=='admitted_count':m['cases'][0]['plans']['robust']['requests']+=1
        elif kind=='corner_charge':m['cases'][0]['plans']['optimistic']['corners'][0]['charge']=[99,1]
        else:m['cases'].pop()
        try:verify(m,src)
        except (AssertionError,KeyError):rejected.append(kind)
        else:raise AssertionError('Corruption survived: '+kind)
    out.update(mutants_rejected=rejected,raw_sha256=hashlib.sha256(raw).hexdigest(),independent_method='Piecewise-linear inverse, no runner import')
    (P/'results/independent-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
