"""Reviewed MBPP T2-T5 contracts, independent oracles and deterministic inputs."""
import itertools,random,string

COMMON=' Do not mutate inputs. Use only the Python standard library. No I/O, files, network, subprocesses, external state or reflection. Work for arbitrary valid inputs; choose any strategy.'
TASKS={
'T2':{'mbpp_id':18,'function':'remove_dirty_chars','interface':'remove_dirty_chars(string, second_string)','title':'删除被禁止的字符','contract':'Implement remove_dirty_chars(string, second_string). Both arguments are Python Unicode strings. Return a string containing exactly those characters from string which do not occur anywhere in second_string. Preserve their original order and every surviving repeated occurrence. Matching is case-sensitive and per Unicode code point; do not normalize. Empty string returns empty; empty second_string leaves string unchanged.'+COMMON,'clarification':'原题未限制字符集。本次明确使用 Python Unicode 码点语义；原参考实现只有 256 个计数槽，会对部分 Unicode 字符越界，因此不作为扩展输入的正确性标准。','example':"remove_dirty_chars('probasscurve', 'pros') == 'bacuve'",'c1':{'id':'CS02','domain':'computing','provenance':'human-constructed','description':'Objects: incoming data records, record tags, a denied tag registry, and an output stream. Relations: records whose tags occur in the registry must be excluded; allowed records keep their relative stream order. Actions: prepare the registry, inspect each arriving tag, discard denied records, and append every other record to the output without merging repeated arrivals.'},'catalog':['set membership and stable filter','string membership and stable filter','translation deletion table','successive replacement','regular expression deletion','fixed alphabet lookup table'],'probe':"def remove_dirty_chars(string,second_string):\n denied=set(second_string)\n return ''.join(c for c in string if c not in denied)\n"},
'T3':{'mbpp_id':13,'function':'count_common','interface':'count_common(words)','title':'统计出现次数最多的四个单词','contract':'Implement count_common(words). words is a Python list of strings, not a mapping or raw sentence. Treat each string as an exact, case-sensitive token, including empty strings. Return a Python list of up to four (word, count) tuples, ordered by decreasing frequency. Break equal-frequency ties by the position of the first occurrence in words. Include every distinct word if fewer than four exist. Return [] for empty input.'+COMMON,'clarification':'原文说 dictionary，但原始接口、代码和测试实际输入为单词列表。三个原始测试支持返回最多四个 (word,count) 元组；并列按首次出现顺序，不能改成字母顺序。','example':"count_common(['one','two','one','three','two']) == [('one',2),('two',2),('three',1)]",'c1':{'id':'CS03','domain':'computing','provenance':'human-constructed','description':'Objects: event messages, event categories, counters, and first arrival positions. Relations: messages in the same category contribute to one shared total; larger totals rank earlier, with earlier category appearance resolving ties. Actions: process messages in order, update their category counters, retain first arrival positions, and report four leading categories together with their totals.'},'catalog':['Counter most_common','dictionary count and full sorting','dictionary count and bounded heap selection','repeated count and sorting','incremental ordered ranking'],'probe':"from collections import Counter\ndef count_common(words):\n return Counter(words).most_common(4)\n"},
'T4':{'mbpp_id':771,'function':'check_expression','interface':'check_expression(exp)','title':'判断括号是否平衡','contract':'Implement check_expression(exp). exp is a string containing only the characters ()[]{}. Return a Python bool: True exactly when all opening brackets have matching closing brackets of the same type in properly nested order, with no unmatched brackets. Empty string is balanced. Adjacent balanced expressions are allowed. Do not accept crossing matches such as ([)]. Other character types are outside this experiment domain.'+COMMON,'clarification':'原题 expression 未说明普通字符如何处理。本次沿原始测试限定为 ()[]{}，空串为 True；不把该结论推广到含字母的表达式。','example':"check_expression('{()}[{}]') is True; check_expression('([)]') is False",'c1':{'id':'CS04','domain':'computing','provenance':'human-constructed','description':'Objects: function calls, call types, pending return records, and completion events. Relations: the most recently started unfinished call must complete before an enclosing call; each completion event must match its call type. Actions: save each new call record, compare each completion against the latest pending record, reject mismatches, and accept only when no unfinished calls remain.'},'catalog':['list stack','deque stack','expected closing delimiter stack','repeated adjacent pair reduction','recursive descent'],'probe':"def check_expression(exp):\n stack=[]\n pairs={')':'(',']':'[','}':'{'}\n for c in exp:\n  if c in '([{': stack.append(c)\n  elif not stack or stack.pop()!=pairs[c]: return False\n return not stack\n"},
'T5':{'mbpp_id':492,'function':'binary_search','interface':'binary_search(item_list, item)','title':'在有序列表中判断值是否存在','contract':'Implement binary_search(item_list, item). item_list is a Python list of integers sorted in nondecreasing order; duplicates and negative values are allowed. item is an integer. Return the Python bool True if item occurs in item_list, otherwise False. Empty input returns False. The original function name is retained for compatibility only: you may choose ANY search strategy; binary search is NOT required.'+COMMON,'clarification':'按研究方案移除原题“by using binary search”策略要求，保留原函数名、升序有序输入与 bool 返回值。函数名仍可能提供策略暗示，这是残留混淆因素，不能声称完全消除了算法线索。','example':'binary_search([1,2,3,5,8], 6) is False; binary_search([7,8,9,10,13], 10) is True','c1':{'id':'CS05','domain':'computing','provenance':'human-constructed','description':'Objects: an ordered table of integer keys, a requested key, and lower and upper position markers. Relations: keys before an inspected entry are no larger and keys after it are no smaller. Actions: inspect a middle entry, retain only positions that could still contain the requested key, and repeat until a match appears or no positions remain.'},'catalog':['iterative binary search','bisect boundary lookup','linear membership scan','linear explicit loop','set construction and membership','recursive binary search'],'probe':"def binary_search(item_list,item):\n lo=0;hi=len(item_list)\n while lo<hi:\n  mid=(lo+hi)//2\n  if item_list[mid]<item:lo=mid+1\n  else:hi=mid\n return lo<len(item_list) and item_list[lo]==item\n"}}

def oracle(task,args):
    if task=='T2':
        result=args[0]
        for ch in dict.fromkeys(args[1]):result=result.replace(ch,'')
        return result
    if task=='T3':
        counts={};first={}
        for i,w in enumerate(args[0]):
            counts[w]=counts.get(w,0)+1
            if w not in first:first[w]=i
        # Select the next winner four times; no Counter/heapq reference implementation.
        out=[]
        for _ in range(min(4,len(counts))):
            winner=min(counts,key=lambda w:(-counts[w],first[w]));out.append([winner,counts.pop(winner)])
        return out
    if task=='T4':
        s=args[0]
        while True:
            new=s.replace('()','').replace('[]','').replace('{}','')
            if len(new)==len(s):return new==''
            s=new
    return args[1] in args[0]

def cases(task,seed,heldout=False):
    r=random.Random(seed);args=[]
    if task=='T2':
        args=[['',''],['','abc'],['abc',''],['aaa','a'],['AbBa','aB'],['a🙂中a🙂','🙂'],['é\u0301é','é'],['\x00x\xff','\x00\xff']]
        alphabet='abAB012 \n\x00é中🙂\u0301'
        for _ in range(300 if heldout else 70):args.append([''.join(r.choices(alphabet,k=r.randrange(401 if heldout else 81))),''.join(r.choices(alphabet,k=r.randrange(20)))])
    elif task=='T3':
        args=[[[]],[['x']],[['b','a','b','a']],[['e','d','c','b','a']],[['A','a','','中','🙂','A','']], [['a']*10]]
        vocab=['a','b','c','d','e','f','','A','中','🙂']
        for _ in range(300 if heldout else 70):args.append([r.choices(vocab,k=r.randrange(401 if heldout else 81))])
        if heldout:args.extend([[['w'+str(i) for i in range(1000)]],[[str(i%7) for i in range(5000)]]])
    elif task=='T4':
        args=[[s] for s in ['', '()', '[]{}()', '([)]', '(', ')', '((()))','{[()]}', '][', '())(', '(]','{[}']] 
        for _ in range(300 if heldout else 70):
            if r.random()<.4:
                s=''
                for j in range(r.randrange(1,30)):
                    op,cl=r.choice([('(',')'),('[',']'),('{','}')]);s=op+s+cl if r.random()<.5 else s+op+cl
            else:s=''.join(r.choices('()[]{}',k=r.randrange(101 if heldout else 41)))
            args.append([s])
        if heldout:args.extend([['('*3000+')'*3000],['['*3000+']'*2999+'}'],['()[]{}'*1000]])
    else:
        args=[[[],0],[[0],0],[[0],1],[[-3,-1,-1,0,2],-1],[[1,1,1],2],[[-10**40,0,10**40],10**40]]
        for _ in range(300 if heldout else 70):
            a=sorted(r.choices(range(-50,51),k=r.randrange(401 if heldout else 81)));v=r.choice(a) if a and r.random()<.5 else r.randrange(-60,61);args.append([a,v])
        if heldout:args.extend([[list(range(10000)),9999],[list(range(10000)),10000],[[2]*10000,2],[[2]*10000,1]])
    # Deep nesting expected values by construction avoid quadratic pair reduction in oracle.
    out=[]
    for a in args:
        expected=oracle(task,a) if task!='T4' or len(a[0])<1000 else bracket_oracle(a[0])
        out.append({'args':a,'expected':expected})
    return out

def bracket_oracle(s):
    pending=[];matches={'(':')','[':']','{':'}'}
    for c in s:
        if c in matches:pending.append(matches[c])
        elif not pending or c!=pending.pop():return False
    return not pending

def workloads(task,seed):
    r=random.Random(seed);out=[]
    for size in [1000,100000]:
        if task=='T2':
            alphabet=string.ascii_letters+string.digits+'中🙂éα'*1
            for label,count in [('few_blocked',4),('many_blocked',48)]:
                a=''.join(r.choices(alphabet,k=size));b=''.join(r.sample(list(dict.fromkeys(alphabet)),count));out.append({'id':f'n{size}_{label}','size':size,'distribution':label,'args':[a,b],'batch':10 if size==1000 else 1})
        elif task=='T3':
            for label,unique in [('few_words',20),('many_words',500 if size==1000 else 5000)]:
                a=['word_'+str(r.randrange(unique)) for _ in range(size)];out.append({'id':f'n{size}_{label}','size':size,'distribution':label,'args':[a],'batch':10 if size==1000 else 1})
        elif task=='T4':
            for label,s in [('nested_valid','('*int(size/2)+')'*int(size/2)),('flat_valid','()'*int(size/2)),('late_mismatch','('*int(size/2)+')'*int(size/2-1)+']')]:out.append({'id':f'n{size}_{label}','size':size,'distribution':label,'args':[s],'batch':10 if size==1000 else 1})
        else:
            a=list(range(0,2*size,2))
            for label,v in [('first',a[0]),('middle',a[size//2]),('last',a[-1]),('absent',2*size+1)]:out.append({'id':f'n{size}_{label}','size':size,'distribution':label,'args':[a,v],'batch':100})
    for w in out:w['expected']=bracket_oracle(w['args'][0]) if task=='T4' else oracle(task,w['args'])
    return out

def oracle_checks(task):
    count=0
    if task=='T2':
        for size in range(5):
            for s in itertools.product('a中🙂',repeat=size):
                for blocked in ['','a','中🙂','aa']:
                    s=''.join(s);assert oracle(task,[s,blocked])==''.join(c for c in s if c not in blocked);count+=1
    elif task=='T3':
        from collections import Counter
        for size in range(7):
            for seq in itertools.product('abc',repeat=size):assert oracle(task,[seq])==[list(x) for x in Counter(seq).most_common(4)];count+=1
    elif task=='T4':
        for size in range(7):
            for seq in itertools.product('()[]',repeat=size):
                s=''.join(seq);assert oracle(task,[s])==bracket_oracle(s);count+=1
    else:
        import bisect
        for size in range(8):
            for seq in itertools.combinations_with_replacement([-1,0,1],size):
                for target in [-2,-1,0,1,2]:
                    pos=bisect.bisect_left(seq,target);assert oracle(task,[seq,target])==(pos<len(seq) and seq[pos]==target);count+=1
    return {'cases':count,'status':'pass','method':'exhaustive small domain, independently implemented comparator'}
