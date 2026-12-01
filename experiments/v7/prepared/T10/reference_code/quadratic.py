def longest_increasing_subsequence(arr):
    depths=[1]*len(arr)
    for i,x in enumerate(arr):
        for j in range(i):
            if arr[j]<x:depths[i]=max(depths[i],depths[j]+1)
    return max(depths,default=0)
