"""Post-hoc independent periodicity evidence, not new benchmark inputs."""
import itertools
from collections import Counter
from run import paths,old_prep,read,save

def period(seq):
    n=len(seq)
    if not n:return 0
    pi=[0]*n
    for i in range(1,n):
        j=pi[i-1]
        while j and seq[i]!=seq[j]:j=pi[j-1]
        if seq[i]==seq[j]:j+=1
        pi[i]=j
    p=n-pi[-1]
    return p if n%p==0 else n

checked=0
for size in range(1,8):
    for seq in itertools.product(['','a','A'],repeat=size):
        p=period(seq);brute=next(i for i in range(1,size+1) if seq[i:]+seq[:i]==seq);assert p==brute
        assert Counter({w:c*(size//p) for w,c in Counter(seq[:p]).items()})==Counter(seq);checked+=1
rows=[]
for w in read(old_prep('T3')/'workloads.json'):
    seq=w['args'][0];p=period(seq);rows.append({'workload':w['id'],'length':len(seq),'first_restoring_period':p,'repetitions':len(seq)//p})
save(paths('T3')[1]/'review/period_workload_evidence.json',{'kind':'independent_posthoc_source_mechanism_analysis_not_new_performance_test','small_sequences_checked':checked,'status':'pass','oracle':'prefix-function periodicity vs brute restoring rotations; frequency scaling vs Counter','workloads':rows,'note':'Fixed benchmark inputs were not changed after seeing the period-based implementation.'})
print('Period mechanism checked on',checked,'small sequences; benchmark periods:',rows)
