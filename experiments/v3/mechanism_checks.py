"""Independent checks of new mechanism encodings; not new formal benchmarks."""
import bisect,inspect,itertools,json
from pathlib import Path
from run import RUN,save

count=0
for size in range(8):
    for bits in itertools.product([0,1],repeat=size):
        ribbon=bytes([0,*bits]);found=(ribbon+ribbon).find(ribbon,1)
        brute=next(i for i in range(1,len(ribbon)+1) if ribbon[i:]+ribbon[:i]==ribbon)
        assert found==brute and (found==1)==(not any(bits));count+=1
save(RUN/'review/restoration_encoding_check.json',{'kind':'independent_local_mechanism_check_not_performance','cases':count,'status':'pass','checks':['Earliest positive full-pattern occurrence equals brute-force first restoring rotation','Sentinel-prefixed ribbon has period one exactly when no forbidden symbol matched'],'bytes_find_contract':bytes.find.__doc__,'note':'Validates this encoding; does not establish natural domain transfer, novelty or speed advantage.'})
save(RUN/'review/bisect_evidence.json',{'module_file':bisect.__file__,'active_bisect_left_module':bisect.bisect_left.__module__,'python_module_source':inspect.getsource(bisect),'note':'The builtin _bisect implementation is active; the Python fallback source documents the same ordered midpoint/boundary procedure. Code equality test after insertion position decides exclusion.'})
print('Restoration encoding checked on',count,'binary ribbons; bisect evidence saved')
