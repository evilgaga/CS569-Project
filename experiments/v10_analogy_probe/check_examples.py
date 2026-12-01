"""Independent exhaustive checks of the tiny worked examples (not entire analogies)."""
import itertools,json,ast
from pathlib import Path
H=Path(__file__).resolve().parent
def solve(t,a):
    if isinstance(a,str) and t!='T4' and '=' in a:
        call=ast.parse('example('+a+')',mode='eval').body
        a={x.arg:ast.literal_eval(x.value) for x in call.keywords}
    if t=='T1':
        assert isinstance(a,dict);xs=a.get('values',a.get('list1',a.get('input')));k=a.get('k',a.get('n'));assert xs is not None and k is not None;return sorted(xs)[:k]
    if t=='T4':
        if isinstance(a,dict):a=a.get('exp',a.get('expression'))
        stack=[];pairs={')':'(',']':'[','}':'{'}
        for x in a:
            if x in '([{':stack.append(x)
            elif not stack or stack.pop()!=pairs[x]:return False
        return not stack
    if t in ['T7','T10']:
        if isinstance(a,dict):a=a.get('A',a.get('arr',a.get('values')))
        assert len(a)<=16
        if t=='T7':return max((sum(a[i] for i in range(len(a)) if mask>>i&1) for mask in range(1,1<<len(a)) if not mask&(mask<<1)),default=0)
        return max((len(s) for mask in range(1<<len(a)) for s in [[a[i] for i in range(len(a)) if mask>>i&1]] if all(x<y for x,y in zip(s,s[1:]))),default=0)
    assert t=='T9' and isinstance(a,dict);x=a['X'][:a['m']];y=a['Y'][:a['n']];assert len(x)<=16
    def contains(s):
        it=iter(y);return all(any(z==c for z in it) for c in s)
    return max((len(s) for mask in range(1<<len(x)) for s in [''.join(x[i] for i in range(len(x)) if mask>>i&1)] if contains(s)),default=0)
def main():
    rows=[]
    for t in ['T1','T4','T7','T9','T10']:
        folder='T7_contract_corrected' if t=='T7' else t
        for i in range(1,6):
            p=H/'runs'/folder/f'trial_{i:02}/generation/parsed.json'
            if not p.exists():continue
            q=json.loads(p.read_text(encoding='utf-8'));ex=q.get('worked_example',{});row=dict(id=f'{t}_{i:02}',example=ex)
            try:
                expected=solve(t,ex['target_input']);row.update(oracle_expected=expected,claimed_expected=ex['expected_result'],correct=type(expected) is type(ex['expected_result']) and expected==ex['expected_result'])
            except Exception as e:row.update(correct=None,error=type(e).__name__)
            rows.append(row)
    (H/'example_checks.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(checked=len(rows),correct=sum(x['correct'] is True for x in rows),unparsed=[x['id'] for x in rows if x['correct'] is None],wrong=[x['id'] for x in rows if x['correct'] is False])))
if __name__=='__main__':main()
