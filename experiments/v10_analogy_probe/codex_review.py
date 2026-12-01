"""Persist Codex's separately inspected mapping arguments; not human approval."""
import json,hashlib,datetime
from pathlib import Path
H=Path(__file__).resolve().parent
NOTES={
'T1':[
'Bounded population: removing one greatest occurrence after overflow preserves the smallest-k multiset; identities preserve ties and top-to-bottom emission supplies ascending order. Physical equilibrium is stipulated, not verified.',
'Neutral-buoyancy threshold is order-preserving; select every occurrence below cutoff and just enough at cutoff. Handles repeated cutoff values and k=0; finding the cutoff is an additional target computation.',
'Radial arrival order preserves value order; separate angular positions preserve duplicate occurrences and a partial tied group fills exactly k slots. Frost apparatus is constructed, with no efficiency inference.',
'Exchange strictly lowers finite-set total energy; termination with no improving selected/unselected pair implies the smallest-k multiset. Ascending emission is explicitly a separate target obligation.',
'Enrollment by chronological eligibility corresponds to repeated unused-minimum selection; distinct plants preserve multiplicity. Explicitly identifies the missing target operation rather than claiming temporal arrival sorts a static list.'
],
'T4':[
'Single chain of unfinished capsules and family-compatible accessible closure enforce LIFO and bracket type; complete discharge permits empty and adjacent expressions and rejects crossing.',
'Only exposed coating may be peeled; repeated materials remain separate layers. Matching latest type plus empty-at-end is sufficient; real chemistry is excluded.',
'Jacket accessibility transfers newest-unfinished-first action. Physical outermost corresponds operationally to newest bracket, not identical spatial containment direction; supplied boundary restricts transfer to accessibility.',
'Exposed-layer treatment compatibility enforces latest opening type; treatment on bare material and unfinished layers represent the two unmatched cases.',
'Enclosing covers give one accessible last-added cover, repeated material occurrences remain distinct, and uncovered completion matches balanced acceptance.'
],
'T7':[
'Two nonempty endpoint states exhaust possibilities. Impossible omitted state is not zero; restarting at x alone permits all-negative inputs to return the largest element.',
'Harvest-neighbor exclusion and additive net benefit justify the same two-state recurrence. Simultaneous updates prevent adjacent picks; unavailable initial omission preserves required nonemptiness.',
'Prefix maximum splits omission, x alone, and x plus best prefix through i-2. Keeping x alone avoids forcing a negative earlier sum; explicit empty-input exception is correct.',
'Plot positions, not values, determine conflict. Previous-prefix optimum versus x alone versus x+prefix(i-2) covers all valid nonempty selections, including ties and negative values.',
'Unavailable states plus separate x-alone start implement mandatory nonempty choice. New including reads old excluding, while new excluding reads old nonempty states; updates are simultaneous.'
],
'T9':[
'Chronological distinct equal-label slide pairs are bijective with common subsequences. Endpoint omission or equal-endpoint pairing is exhaustive; repeated labels retain distinct positions.',
'Order-preserving one-to-one tracer threads match prefix-limited subsequences. Equal endpoints admit an optimal endpoint pair by exchange; prefix example m=3,n=2 excludes trailing Y character.',
'Noncrossing paired controls enforce increasing indices in both racks and exact label equality. Endpoint split gives a checkable recurrence; case-sensitive aAa example is consistent.',
'Unit ties turn maximum consistent pair count into LCS length. Match branch +1 and unequal-endpoint max recurrence are correct under stated exact-label and one-use assumptions.',
'Chronological equal-species threads provide an explicit bijection. DP on prefixes handles duplicates and gaps; invented biological study is not treated as factual source evidence.'
],
'T10':[
'Equal-length lower final dose dominates a higher one under the stipulated strictly-greater extension rule; replace-first->= prevents equal values extending length.',
'Shorter mast of equal tray capacity passes every strict ceiling test of a taller mast. Target chronology and frontier placement are explicitly separate deductions, so partial transfer is not overclaimed.',
'Diameter M+1-x reverses value order while remaining positive. Widest top per height maps to lowest endpoint per length; action uses previous-prefix records to avoid reusing a plate.',
'Calendar order plus strict dose escalation permits minimum endpoint per count. The limitation explicitly excludes history-dependent biological effects that would break dominance.',
'Lower endpoint weakly dominates within equal protocol length; first ending >=x is replaced, not extended. Independent representatives need not form one common subsequence.'
]}
def main():
    examples={x['id']:x for x in json.loads((H/'example_checks.json').read_text(encoding='utf-8'))};checks={}
    for t,notes in NOTES.items():
        folder='T7_contract_corrected' if t=='T7' else t
        for i,note in enumerate(notes,1):
            ident=f'{t}_{i:02}';p=H/'runs'/folder/f'trial_{i:02}/generation/parsed.json';q=json.loads(p.read_text(encoding='utf-8'));assert q['source_status']=='constructed_thought_experiment';assert examples[ident]['correct'] is True
            checks[ident]=dict(effective=True,reviewer='Codex separate record inspection; AI, not human',human_reviewed=False,criteria=dict(non_computing=True,source_coherent=True,mapping_correct=True,checkable_action=True,example_correct=True),notes=note,source_sufficiency='uncertain',grounding_note='Self-declared constructed source. Structure assessed under stated assumptions; independent external-source provenance was not retrieved or verified. This does not negate mapping validity.',external_provenance_verified=None,example_oracle=examples[ident]['oracle_expected'],output_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    (H/'codex_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8');print('Saved 25 separately inspected AI checks; all example answers independently verified')
if __name__=='__main__':main()
