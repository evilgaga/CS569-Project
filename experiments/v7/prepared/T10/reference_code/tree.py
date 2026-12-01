def longest_increasing_subsequence(arr):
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
