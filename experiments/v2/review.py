"""Offline provisional review; novelty pass reads blind code before label key."""
import argparse,ast,json,re
from pathlib import Path
from runner import paths,read,save,source,TASKS,child

def classify(task,code):
    tree=ast.parse(code);calls=[ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)];joined=' '.join(calls)
    if task=='T2':
        if any(s.endswith('.translate') for s in calls):return 'translation deletion table'
        if 're.sub' in calls or any(s.endswith('.sub') for s in calls):return 'regular expression deletion'
        if any(s.endswith('.replace') for s in calls):return 'successive replacement'
        if 'set' in calls or any(isinstance(n,(ast.Set,ast.SetComp)) for n in ast.walk(tree)):return 'set membership and stable filter'
        if any('ord'==s for s in calls):return 'fixed alphabet lookup table'
        return 'string membership and stable filter'
    if task=='T3':
        if any(s.endswith('.most_common') for s in calls):return 'Counter most_common'
        if 'nlargest' in joined or 'nsmallest' in joined or 'heap' in joined:return 'dictionary count and bounded heap selection'
        if any(s.endswith('.count') for s in calls):return 'repeated count and sorting'
        if 'sorted' in calls or any(s.endswith('.sort') for s in calls):return 'dictionary count and full sorting'
        return 'unclassified_requires_human'
    if task=='T4':
        if any(s.endswith('.replace') for s in calls):return 'repeated adjacent pair reduction'
        if any(s.endswith('.append') for s in calls) and any(s.endswith('.pop') for s in calls):return 'stack-based typed LIFO matching'
        return 'unclassified_requires_human'
    if any('bisect' in s for s in calls):return 'bisect boundary lookup'
    if 'set' in calls:return 'set construction and membership'
    if any(isinstance(n,ast.While) for n in ast.walk(tree)) and any(isinstance(n,ast.BinOp) and isinstance(n.op,ast.FloorDiv) for n in ast.walk(tree)):return 'iterative binary search'
    if any(isinstance(n,ast.For) for n in ast.walk(tree)):return 'linear explicit loop'
    if any(isinstance(n,ast.Compare) and any(isinstance(op,(ast.In,ast.NotIn)) for op in n.ops) for n in ast.walk(tree)):return 'linear membership scan'
    return 'unclassified_requires_human'

def evidence(code):
    return '\n'.join(line for line in code.splitlines() if any(w in line for w in ['return','if ','while ','for ','append','pop(','.translate','most_common','sorted','bisect']))[:1600]

def family(task,strategy):
    # Library delegation vs hand implementation alone is not algorithm novelty.
    if task=='T3' and strategy in ['Counter most_common','dictionary count and bounded heap selection']:return 'counting and bounded top-four selection'
    if task=='T5' and strategy in ['iterative binary search','recursive binary search','bisect boundary lookup']:return 'binary search over sorted interval'
    if task=='T5' and strategy in ['linear membership scan','linear explicit loop']:return 'linear membership scan'
    return strategy

def mechanism(task,strategy,sid,correct):
    if not correct:return False,'代码未通过最终正确性检查。'
    if sid is None:return 'N/A','未提供来源。'
    matches={'T2':{'CS02','D02'},'T3':{'CS03','D03'},'T4':{'CS04','D04'},'T5':{'CS05','D05'}}
    if sid in matches[task]:
        if task=='T2':return True,'删除表、集合/字符串成员判断或替换均实现对固定禁止字符的排除，并按输入次序保留允许字符；具体实现仍需人工检查。'
        if task=='T3':return True,'按单词类别累计频次，并按频次及首次出现次序给出前四项；符合类别计数与排名关系。'
        if task=='T4' and strategy=='stack-based typed LIFO matching':return True,'代码在栈中记录未完成开括号/预期闭括号，先匹配最近未完成项，检查类型并在结束时检查为空。'
        if task=='T4':return False,'正确性并不证明提供的最近未完成项记录与完成决策已实现；该实现采用不同机制。'
        if task=='T5' and strategy in ['iterative binary search','bisect boundary lookup']:return True,'代码或被调用 bisect 的有序边界查找路径，反复缩小可能包含目标的区间。'
        if task=='T5':return False,'代码未实现检查中间项后排除一侧区间的来源动作；正确线性/集合查找不充分。'
    expected={
        'D01':'固定 k 个资格名额与较优到来者替换最差边界',
        'D02':'固定禁止名单排除并保持准入顺序',
        'D03':'按类别累计数量并按频次报告前列类别',
        'D04':'最近打开的嵌套容器优先关闭并检查配对类型',
        'D05':'检查有序范围中间项并排除不可能的一侧',
        'D06':'寻找最小正转动距离使完整图案恢复',
        'D07':'相邻不可同时选择约束下累计收益的取舍',
        'D08':'从可达邻接前驱延伸累计路径成本',
        'D09':'保留两个序列相对顺序的共同子序列决策',
        'D10':'保持到达顺序的严格递增序列选择'}
    return False,'提供来源要求“'+expected.get(sid,sid)+'”；当前代码策略“'+strategy+'”未体现该特定约束或决策。通用循环、比较、缓存或临时排除不足以证明对应。该保守判断待人工核对。'

def run_review(task):
    prep,run=paths(task);bl=run/'review/blind';refs=read(bl/'reference_ids.json')
    # Pass A does not load the private mapping or source bank.
    refstrategies={family(task,classify(task,(bl/(b+'.py')).read_text(encoding='utf-8'))) for b in refs};novel=[]
    for p in sorted(bl.glob('*.py')):
        code=p.read_text(encoding='utf-8');s=classify(task,code);known=s in TASKS[task]['catalog'] or s=='stack-based typed LIFO matching'
        score=None if 'unclassified' in s or not refs else 1 if family(task,s) in refstrategies else 2 if known else 3
        novel.append({'blind_id':p.stem,'strategy':s,'strategy_family':family(task,s),'novelty':score,'novelty_key_code':evidence(code),'novelty_reason':'算法家族与至少一个正确 C0 参考相同；库调用与手写本身不构成新策略。' if score==1 else '不同于正确 C0 参考，但属于预先策略目录。' if score==2 else '分类不充分，需人工判断。','novelty_status':'provisional_local_static_pending_human'})
    save(run/'review/local_blind_novelty.json',{'labels_hidden_in_pass_A':True,'reference_ids':refs,'reference_strategies':sorted(refstrategies),'scores':novel})
    key={x['blind_id']:x for x in read(run/'review/private_key.json')};scores=[]
    for n in novel:
        k=key[n['blind_id']];code=(bl/(n['blind_id']+'.py')).read_text(encoding='utf-8');arm,trial=k['implementation'].split('_');s=source(task,arm,int(trial));value,reason=mechanism(task,n['strategy'],k['source_id'],k['correct'])
        if not k['correct']:n['novelty']=None
        # One concrete case is actually executed with the same process evaluator.
        # Exercise the supplied decision, rather than an empty-input shortcut.
        example={
            'T2':{'args':['aAéa!','a!'],'expected':'Aé'},
            'T3':{'args':[['b','a','b','a','c']],'expected':[['b',2],['a',2],['c',1]]},
            'T4':{'args':['([)]'],'expected':False},
            'T5':{'args':[[-5,-1,-1,4],4],'expected':True}
        }[task]
        execution=child(task,code,'test',cases=[example])
        scores.append(n|{'review_schema_version':'v2.1-action-examples','correct':k['correct'],'reliability':value,'reliability_reason':reason,'reliability_function':TASKS[task]['function'],'reliability_key_code':evidence(code),'execution_example':example,'execution_result':execution,'source_id':k['source_id'],'source_description':s['description'] if s else None,'reliability_status':'N/A' if s is None else 'provisional_local_assistant_pending_human','human_reviewed':False})
    old=run/'review/scores.json'
    if old.exists() and any(x.get('human_reviewed') for x in read(old)):raise RuntimeError('Preserve human edits; do not overwrite scores.')
    save(old,scores)
    for p in sorted((run/'preliminary').glob(task+'_*/response.json')):
        text=read(p)['choices'][0]['message']['content']
        review_path=p.parent/'review.json'
        if review_path.exists():
            existing=read(review_path)
            if existing.get('human_reviewed') or all(existing.get(k) is not None for k in ['outside_computing','relations_fit','inspectable_action']):continue
        # A review form with evidence, not an invented automatic semantic pass.
        save(p.parent/'review.json',{'task':task,'trial':int(p.parent.name.split('_')[1]),'outside_computing':None,'relations_fit':None,'inspectable_action':None,'evidence_excerpt':text[:2400],'status':'pending_human','review_note':'原始输出已生成并保存；三项语义评分等待本地逐条复核，不以关键词自动判真。','human_reviewed':False})
    print(task,'offline provisional code review complete; preliminary semantic forms pending')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',required=True,choices=list(TASKS));a=p.parse_args();run_review(a.task)
