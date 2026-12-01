"""Human-constructed paired stimuli for B and offline examples, NOT LLM sources."""
import workflow as w
DATA={
 'T9':[
 ('grid','A raster scanline processor','Two character-prefix boundaries',[
  ('relation','A cell depends on its upper, left and diagonal neighbors; boundary scores start at zero.'),
  ('action','Visit cells in row order, using diagonal plus one for matching labels and the larger axial score otherwise.'),
  ('decision','Retain only preceding and current rows, and return the terminal score after the last row.')]),
 ('bits','A packed-register frontier processor','A character-position mask processor',[
  ('relation','A bit marks a unit increase between adjacent scores, while symbol masks encode compatible positions.'),
  ('action','For frontier S and mask M, compute U=S|M and V=(S<<1)|1, then set S=U&~(U-V).'),
  ('decision','Process symbols in order and count the final frontier bits; restrict masks to the specified prefix.')]),
 ('sparse','An indexed stream-join processor','A matching-position chain processor',[
  ('relation','A valid chain uses increasing positions in both input orders and matching labels at each pair.'),
  ('action','Index positions by label and visit each arriving label’s matching positions in descending order.'),
  ('decision','Replace the first minimal endpoint not smaller than each position, or append; report endpoint count.')])],
 'T10':[
 ('tails','A minimum-resource pipeline scheduler','An increasing-subsequence frontier processor',[
  ('relation','One slot represents each attainable length; its value is the smallest possible terminal requirement for that length.'),
  ('action','Process arrivals in original order and use binary search for the first slot not smaller than the new value.'),
  ('decision','Replace that slot or append when absent; equal values replace, and occupied slots give the result.')]),
 ('tree','An ordered database aggregate index','A value-ranked subsequence-depth index',[
  ('relation','Only earlier records with strictly smaller keys may contribute to a new record’s predecessor score.'),
  ('action','Compress keys into ordered ranks, query a Fenwick prefix maximum below the current rank, and add one.'),
  ('decision','Apply maximum updates at the current rank after querying and retain the largest score; empty input gives zero.')]),
 ('quadratic','An acyclic build-dependency evaluator','An ordered subsequence-depth evaluator',[
  ('relation','An earlier position precedes the current position exactly when its label is strictly smaller.'),
  ('action','Visit positions in order and individually inspect every earlier position, retaining the largest eligible cached depth.'),
  ('decision','Cache that maximum plus one, using one without predecessors; return the greatest depth, or zero for empty input.')])]
}

def bundle(task):
    candidates=[]
    for family,source,target,clauses in DATA[task]:
        core=[dict(id=f'K{i+1}',kind=kind,text=text) for i,(kind,text) in enumerate(clauses)]
        body=' '.join(x['text'] for x in core)
        def render(entity):
            return f'Objects: {entity} maintains ordered records and state. Relations and Actions: {body} Mapping: records, labels and final scores correspond to the task inputs and requested length.'
        candidates.append(dict(id=family,shared_core=core,analogy=render(source),direct=render(target),analogy_clause_ids=[x['id'] for x in core],direct_clause_ids=[x['id'] for x in core],information_alignment='Only the opening source/target framing differs; canonical relations/actions/decisions and final target mapping are identical. Human semantic and source-quality review is still required.'))
    q=dict(kind='human_constructed_B_stimuli_and_mock_only_not_LLM_sources',candidates=candidates)
    w.check_material(q);return q

def main():
    for task in w.CONFIG['tasks']:
        q=bundle(task);w.save(w.pdir(task)/'B_materials.json',q)
        for block in [x for x in w.read(w.HERE/'schedule.json') if x['task']==task]:
            for stage in ['B0','B1']:
                cards=w.presented(q,stage,block['candidate_order']);w.save(w.pdir(task)/f"prompts/block_{block['block']:03}/{stage}.json",w.messages(task,block['profile'],stage,cards=cards))
    print('fixed B materials and 40 draft selection prompts; manual construction, human review pending')
if __name__=='__main__':main()
