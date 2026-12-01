"""Paired block estimators; fixture validation only until real outcomes exist."""
import itertools,math,random,statistics

def quantile(values,q):
    xs=sorted(values);p=(len(xs)-1)*q;i=int(p);j=min(i+1,len(xs)-1);return xs[i]+(xs[j]-xs[i])*(p-i)

def paired_summary(left,right,seed=172026,repeats=10000,binary=False):
    if len(left)!=len(right) or not left:raise ValueError('nonempty matched complete pairs required')
    d=[float(x)-float(y) for x,y in zip(left,right)];rng=random.Random(seed)
    boot=[statistics.mean(rng.choices(d,k=len(d))) for _ in range(repeats)]
    result=dict(pairs=len(d),mean_difference=statistics.mean(d),bootstrap_95=[quantile(boot,.025),quantile(boot,.975)],unit='paired block',interval='percentile bootstrap; exploratory at n=10')
    if binary:
        if any(x not in [0,1,False,True] for x in list(left)+list(right)):raise ValueError('binary required')
        plus=sum(x>0 for x in d);minus=sum(x<0 for x in d);n=plus+minus
        p=min(1.,2*sum(math.comb(n,k) for k in range(min(plus,minus)+1))/2**n) if n else 1.
        result.update(discordant_positive=plus,discordant_negative=minus,exact_p=p)
    else:
        if len(d)>20:raise ValueError('exact sign-flip enumeration limited to 20 pairs')
        observed=abs(sum(d));n=sum(abs(sum(sign*x for sign,x in zip(signs,d)))>=observed-1e-12 for signs in itertools.product([-1,1],repeat=len(d)))
        result['exact_p']=n/(2**len(d))
        result['test']='paired sign-flip randomization, exchangeability under the null'
    return result

def holm(ps):
    order=sorted(range(len(ps)),key=lambda i:ps[i]);out=[None]*len(ps);running=0.
    for rank,i in enumerate(order):running=max(running,min(1.,ps[i]*(len(ps)-rank)));out[i]=running
    return out

def selection_loss(selected,reference):
    if selected<=0 or reference<=0:raise ValueError('positive times required')
    return selected/reference

def combined_log_loss(ratios):
    if not ratios or any(x<=0 for x in ratios):raise ValueError('positive losses required')
    return math.exp(statistics.mean(math.log(x) for x in ratios))
