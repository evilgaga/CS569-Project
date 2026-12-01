"""Versioned task contract and independent oracle; never sent to generation model."""
import random
from collections import Counter

INTERFACE='small_nnum(list1, n)'
CONTRACT='''Implement small_nnum(list1, n). list1 is a Python list of integers (possibly empty, negative, or repeated). n is a nonnegative integer. Return a Python list of the min(n, len(list1)) smallest values in ascending order. Preserve repeated occurrences. Return [] when n is zero. If n exceeds the input length, return all values in ascending order. Do not mutate list1. Only Python standard library is allowed. Do not perform I/O, access files, network, subprocesses, or external state. Choose any strategy. The function must work for arbitrary valid inputs, not only examples.'''

def oracle(values,n):
    # Count multiplicities, then order distinct keys: independent of MBPP heapq reference.
    counts=Counter(values); out=[]
    for v in sorted(counts):
        take=min(counts[v],n-len(out)); out.extend([v]*take)
        if len(out)==n: break
    return out

def cases(seed,heldout=False):
    r=random.Random(seed)
    data=[([],0),([],3),([1],0),([1],1),([1],4),([3,-1,3,-1,0],4),([2]*8,5),([9,8,7,6],3),([-10**40,10**40,0],2)]
    for _ in range(300 if heldout else 60):
        size=r.randrange(0,301 if heldout else 61)
        a=[r.randint(-100,100) for _ in range(size)]
        data.append((a,r.randrange(size+5)))
    if heldout:
        for a in [list(range(5000)),list(range(4999,-1,-1)),[1,-1]*2500]:
            for k in [0,1,10,100,len(a),len(a)+3]: data.append((a,k))
    return [{'values':a,'n':n,'expected':oracle(a,n)} for a,n in data]

def workloads(config):
    r=random.Random(config['benchmark_seed']); out=[]
    for w in config['workloads']:
        for dist in config['distributions']:
            bound=10**9 if dist=='wide_random' else 50
            a=[r.randint(-bound,bound) for _ in range(w['size'])]
            out.append(dict(w,distribution=dist,id=f"n{w['size']}_k{w['k']}_{dist}",values=a,expected=oracle(a,w['k'])))
    return out
