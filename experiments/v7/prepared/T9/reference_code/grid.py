def longest_common_subsequence(X,Y,m,n):
    row=[0]*(n+1)
    for x in X[:m]:
        diag=0
        for j in range(1,n+1):
            old=row[j]
            row[j]=diag+1 if x==Y[j-1] else max(row[j],row[j-1])
            diag=old
    return row[n]
