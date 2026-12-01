from bisect import bisect_left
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
