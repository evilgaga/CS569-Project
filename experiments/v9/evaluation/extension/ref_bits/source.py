def longest_common_subsequence(X,Y,m,n):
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
