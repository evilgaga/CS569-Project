"""New task contracts; mathematical oracles independent of MBPP reference code."""
import itertools,random,bisect,functools
COMMON=' Do not mutate inputs. Use only Python standard library. No I/O, files, network, subprocesses, external state or reflection. Choose any strategy.'
TASKS={
'T6':dict(mbpp_id=9,function='find_Rotations',interface='find_Rotations(str)',title='字符串首次恢复的旋转距离',contract='Implement find_Rotations(str). str is a Python Unicode string. Return the smallest positive left rotation distance in 1..len(str) that restores the identical string; rotating the full length is permitted. Return 0 for empty input. Matching is exact per code point, case-sensitive, without normalization.'+COMMON,clarification='原题问恢复原字符串的最小旋转次数；每次旋转一个码点，不是最小字典序旋转。空串按原参考实现返回0。',catalog=['rotation enumeration','divisor periodicity test','prefix function periodicity','Z function periodicity','doubled string search'],probe="def find_Rotations(str):\n n=len(str)\n return next((p for p in range(1,n+1) if n%p==0 and str==str[:p]*(n//p)),0)\n"),
'T7':dict(mbpp_id=895,function='max_sum_subseq',interface='max_sum_subseq(A)',title='非相邻元素最大和',contract='PENDING_T7_USER_CONTRACT',clarification='全负数是否允许空选择需要确认；不以参考代码独占定义。',catalog=['take skip dynamic programming','prefix dynamic programming','memoized recursion','exhaustive independent subsets'],probe="def max_sum_subseq(A):\n if not A:return 0\n a=b=0\n for x in A:a,b=b,max(b,a+x)\n return b if b else max(A)\n"),
'T8':dict(mbpp_id=1,function='min_cost',interface='min_cost(cost, m, n)',title='网格最小成本路径',contract='Implement min_cost(cost, m, n). cost is a nonempty rectangular list of lists of integers (negative entries allowed). m,n are valid zero-based destination indices. Start at (0,0), reach (m,n), moving one cell right, down, or diagonally down-right. Return the minimum sum of all visited cell costs, including both endpoints. Cells outside the destination rectangle cannot be visited on a valid path. Return an int, not the path.'+COMMON,clarification='保留原测试和参考实现的右、下、右下对角三种移动；非方阵和非末尾目的地有效。原参考固定3×3数组是实现限制，不是输入契约。负成本下依赖仍无环。',catalog=['full table dynamic programming','rolling row dynamic programming','memoized recursion','DAG relaxation','priority queue shortest path','exhaustive path recursion'],probe="def min_cost(cost,m,n):\n row=[float('inf')]*(n+1)\n for i in range(m+1):\n  diag=float('inf')\n  for j in range(n+1):\n   old=row[j]\n   row[j]=cost[i][j]+(0 if i==j==0 else min(old,row[j-1] if j else float('inf'),diag))\n   diag=old\n return row[n]\n"),
'T9':dict(mbpp_id=187,function='longest_common_subsequence',interface='longest_common_subsequence(X, Y, m, n)',title='最长公共子序列长度',contract='Implement longest_common_subsequence(X,Y,m,n). X,Y are Python Unicode strings. m,n are integers with 0<=m<=len(X), 0<=n<=len(Y). Return the length of a longest common subsequence of X[:m] and Y[:n]. A subsequence preserves order but need not be contiguous. Exact case-sensitive code point equality; return an int, not a sequence. Empty prefix gives 0.'+COMMON,clarification='原函数虽名为subsequence，实际返回长度。保留m,n作为前缀长度，不默认为整个字符串；非连续匹配有效。',catalog=['full table dynamic programming','rolling row dynamic programming','memoized recursion','naive recursion','bitset LCS','sparse matching subsequence algorithm'],probe="def longest_common_subsequence(X,Y,m,n):\n row=[0]*(n+1)\n for x in X[:m]:\n  diag=0\n  for j in range(1,n+1):\n   old=row[j]\n   row[j]=diag+1 if x==Y[j-1] else max(row[j],row[j-1])\n   diag=old\n return row[n]\n"),
'T10':dict(mbpp_id=548,function='longest_increasing_subsequence',interface='longest_increasing_subsequence(arr)',title='最长严格递增子序列长度',contract='Implement longest_increasing_subsequence(arr). arr is a Python list of integers. Return the length of a longest strictly increasing subsequence, preserving input order without requiring contiguity. Equal values cannot extend a subsequence. Empty list gives 0. Return an int, not a subsequence.'+COMMON,clarification='保留严格大于语义，重复值不能延长。空输入返回0，与原参考一致。',catalog=['quadratic endpoint dynamic programming','patience tails and binary search','coordinate compressed tree','memoized recursion','exhaustive subsequences'],probe="from bisect import bisect_left\ndef longest_increasing_subsequence(arr):\n tails=[]\n for x in arr:\n  p=bisect_left(tails,x)\n  if p==len(tails):tails.append(x)\n  else:tails[p]=x\n return len(tails)\n")}

def oracle(t,a):
 if t=='T6':
  s=a[0];return next((p for p in range(1,len(s)+1) if s[p:]+s[:p]==s),0)
 if t=='T7':
  xs=a[0]
  if not xs:return 0
  @functools.lru_cache(None)
  def best(i):return 0 if i>=len(xs) else max(best(i+1),xs[i]+best(i+2))
  # Recursion restricted to small test inputs; workload oracle uses independent table below.
  v=best(0);return max(xs) if v==0 and max(xs)<0 else v
 if t=='T8':
  c,m,n=a
  @functools.lru_cache(None)
  def f(i,j):
   if i==j==0:return c[0][0]
   return c[i][j]+min(f(i-di,j-dj) for di,dj in [(1,0),(0,1),(1,1)] if i>=di and j>=dj)
  return f(m,n)
 if t=='T9':
  x,y,m,n=a;prev=[0]*(n+1)
  for ch in x[:m]:
   row=[0]
   for j,b in enumerate(y[:n]):row.append(prev[j]+1 if ch==b else max(prev[j+1],row[-1]))
   prev=row
  return prev[-1]
 xs=a[0];d=[1]*len(xs)
 for i,x in enumerate(xs):d[i]=1+max((d[j] for j in range(i) if xs[j]<x),default=0)
 return max(d,default=0)

def brute(t,a):
 if t=='T6':
  s=a[0];return next((p for p in range(1,len(s)+1) if len(s)%p==0 and s[:p]*(len(s)//p)==s),0)
 if t=='T7':
  xs=a[0];return max((sum(xs[i] for i in range(len(xs)) if mask>>i&1) for mask in range(1,1<<len(xs)) if not mask&(mask<<1)),default=0)
 if t=='T8':
  c,m,n=a
  def go(i,j):return c[i][j]+(0 if (i,j)==(m,n) else min(go(i+di,j+dj) for di,dj in [(1,0),(0,1),(1,1)] if i+di<=m and j+dj<=n))
  return go(0,0)
 if t=='T9':
  x,y,m,n=a;x=x[:m];y=y[:n];best=0
  for mask in range(1<<len(x)):
   seq=[x[i] for i in range(len(x)) if mask>>i&1];it=iter(y)
   if all(any(c==v for c in it) for v in seq):best=max(best,len(seq))
  return best
 xs=a[0];best=0
 for mask in range(1<<len(xs)):
  s=[xs[i] for i in range(len(xs)) if mask>>i&1]
  if all(p<q for p,q in zip(s,s[1:])):best=max(best,len(s))
 return best

def checks(t):
 r=random.Random(517);count=0
 for _ in range(180):
  if t in ['T6','T9']:
   x=''.join(r.choices('abA',k=r.randrange(9)));a=[x] if t=='T6' else [x,''.join(r.choices('abA',k=8)),r.randrange(len(x)+1),r.randrange(9)]
  elif t=='T8':a=[[[r.randrange(-3,6) for _ in range(4)] for _ in range(3)],r.randrange(3),r.randrange(4)]
  else:a=[[r.randrange(-5,8) for _ in range(r.randrange(9))]]
  assert oracle(t,a)==brute(t,a),(t,a);count+=1
 return {'status':'pass','cases':count,'method':'independent enumerative small-case oracle crosschecks'}

def cases(t,seed,held=False):
 r=random.Random(seed);aa=[]
 if t=='T6':aa=[[s] for s in ['','a','aaaa','abab','ababa','abcabc','AaAa','中🙂中🙂','aaaab']]
 if t=='T7':aa=[[x] for x in [[],[-5],[-5,-2],[-3,0,-4],[1,2,3],[4,1,1,4],[0,0],[-2,-1,-3]]]
 if t=='T8':aa=[[[[5]],0,0],[[[1,9,1],[9,1,9]],1,2],[[[-1,2],[3,-4]],1,1]]
 if t=='T9':aa=[['','a',0,1],['abc','ac',3,2],['abc','abc',1,3],['Aa','aA',2,2],['aaaa','aa',4,2]]
 if t=='T10':aa=[[x] for x in [[],[1],[2,2,2],[3,2,1],[1,3,2,4],[-3,-2,-1],[2,1,2,1,2]]]
 for _ in range(150 if held else 45):
  if t=='T6':
   p=''.join(r.choices('abA中🙂',k=r.randrange(1,15)));s=p*r.randrange(1,7) if r.random()<.5 else ''.join(r.choices('abA中🙂',k=r.randrange(80)));aa.append([s])
  elif t=='T7':aa.append([[r.randrange(-20,30) for _ in range(r.randrange(60 if held else 25))]])
  elif t=='T8':
   h,w=r.randrange(1,9),r.randrange(1,9);aa.append([[[r.randrange(-5,20) for _ in range(w)] for _ in range(h)],r.randrange(h),r.randrange(w)])
  elif t=='T9':
   x=''.join(r.choices('abA中',k=r.randrange(25)));y=''.join(r.choices('abA中',k=r.randrange(25)));aa.append([x,y,r.randrange(len(x)+1),r.randrange(len(y)+1)])
  else:aa.append([[r.randrange(-20,20) for _ in range(r.randrange(100 if held else 30))]])
 if held:
  if t=='T6':aa.extend([['a'*1999+'b'],['abcd'*500]])
  if t=='T9':aa.extend([['a'*100,'b'*100,100,100],['ab'*60,'ba'*60,120,120]])
  if t=='T10':aa.extend([[list(range(1000))],[list(range(1000,0,-1))],[[5]*1000]])
 return [{'args':a,'expected':oracle(t,a)} for a in aa]

def workloads(t,seed):
 r=random.Random(seed);out=[]
 sizes={'T6':[100,10000],'T7':[100,10000],'T8':[10,100],'T9':[30,300],'T10':[100,10000]}[t]
 for size in sizes:
  if t=='T6':items=[('periodic',['abcd'*(size//4)]),('near_periodic',['a'*(size-1)+'b'])]
  elif t=='T7':items=[('mixed',[[r.randrange(-20,50) for _ in range(size)]]),('all_negative',[[-r.randrange(1,50) for _ in range(size)]])]
  elif t=='T8':items=[('positive',[[[r.randrange(1,30) for _ in range(size)] for _ in range(size)],size-1,size-1]),('mixed',[[[r.randrange(-10,30) for _ in range(size)] for _ in range(size)],size-1,size-1])]
  elif t=='T9':items=[('small_alphabet',[''.join(r.choices('abcd',k=size)),''.join(r.choices('abcd',k=size)),size,size]),('disjoint',['a'*size,'b'*size,size,size])]
  else:items=[('random',[[r.randrange(size//2+1) for _ in range(size)]]),('descending',[list(range(size,0,-1))]),('increasing',[list(range(size))])]
  for label,args in items:
   if t=='T7':
    xs=args[0];d=[0]*(len(xs)+2)
    for i in range(len(xs)-1,-1,-1):d[i]=max(d[i+1],xs[i]+d[i+2])
    expected=d[0] if d[0]>0 else max(xs)
   elif t=='T10' and size>1000:
    tails=[]
    for x in args[0]:
     j=bisect.bisect_left(tails,x)
     if j==len(tails):tails.append(x)
     else:tails[j]=x
    expected=len(tails)
   else:expected=oracle(t,args)
   out.append(dict(id=f'n{size}_{label}',size=size,distribution=label,args=args,expected=expected,batch=5 if size==sizes[0] else 1))
 return out
