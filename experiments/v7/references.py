"""Handwritten known strategies, evaluation references only; never LLM results."""
CODE = {
 'T9': {
 'grid': '''def longest_common_subsequence(X,Y,m,n):
    row=[0]*(n+1)
    for x in X[:m]:
        diag=0
        for j in range(1,n+1):
            old=row[j]
            row[j]=diag+1 if x==Y[j-1] else max(row[j],row[j-1])
            diag=old
    return row[n]
''',
 'bits': '''def longest_common_subsequence(X,Y,m,n):
    if m>n:X,Y,m,n=Y,X,n,m
    masks={}
    for i in range(m):masks[X[i]]=masks.get(X[i],0)|(1<<i)
    state=0
    for x in Y[:n]:
        mask=masks.get(x,0)
        if mask:
            u=state|mask
            state=u&~(u-((state<<1)|1))
    return state.bit_count()
''',
 'sparse': '''from bisect import bisect_left
def longest_common_subsequence(X,Y,m,n):
    if m>n:X,Y,m,n=Y,X,n,m
    positions={}
    for i in range(m):positions.setdefault(X[i],[]).append(i)
    tails=[]
    for x in Y[:n]:
        for p in reversed(positions.get(x,[])):
            k=bisect_left(tails,p)
            if k==len(tails):tails.append(p)
            else:tails[k]=p
    return len(tails)
'''
 },
 'T10': {
 'tails': '''from bisect import bisect_left
def longest_increasing_subsequence(arr):
    tails=[]
    for x in arr:
        p=bisect_left(tails,x)
        if p==len(tails):tails.append(x)
        else:tails[p]=x
    return len(tails)
''',
 'tree': '''def longest_increasing_subsequence(arr):
    values=sorted(set(arr));ranks={x:i+1 for i,x in enumerate(values)}
    tree=[0]*(len(values)+1);answer=0
    for x in arr:
        k=ranks[x]-1;best=0
        while k:
            best=max(best,tree[k]);k-=k&-k
        best+=1;answer=max(answer,best);k=ranks[x]
        while k<len(tree):
            tree[k]=max(tree[k],best);k+=k&-k
    return answer
''',
 'quadratic': '''def longest_increasing_subsequence(arr):
    depths=[1]*len(arr)
    for i,x in enumerate(arr):
        for j in range(i):
            if arr[j]<x:depths[i]=max(depths[i],depths[j]+1)
    return max(depths,default=0)
'''
 }
}
FAMILIES={'T9':{'grid':'rolling row dynamic programming','bits':'bitset LCS','sparse':'sparse matching subsequence algorithm'},'T10':{'tails':'patience tails and binary search','tree':'coordinate compressed tree','quadratic':'quadratic endpoint dynamic programming'}}
