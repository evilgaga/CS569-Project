def binary_search(item_list,item):
 lo=0;hi=len(item_list)
 while lo<hi:
  mid=(lo+hi)//2
  if item_list[mid]<item:lo=mid+1
  else:hi=mid
 return lo<len(item_list) and item_list[lo]==item
