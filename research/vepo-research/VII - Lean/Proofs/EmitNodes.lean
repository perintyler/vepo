import EmitScore
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

open Attached Routed

def cap (T s : Nat) := T+s+s+2+T
def frame (ids : Word) (T s : Nat) :=
  List.range' T (s+s+2) ++ ids.map (tailID (T+s) s)

theorem space (h : Bound (visible ids) H T) (i : a∈ids) :
    Room (visible ids) (wired (visible ids) T s a) T (cap T s) := by
  refine ⟨Attached.legal h i,Attached.late,by unfold cap;omega,?_⟩
  rintro z (_|_|⟨y,j,rfl⟩)
  · unfold cap;omega
  · unfold cap;omega
  have := h.visible _ j
  unfold tailID cap;omega

theorem frameLaw : x∈frame ids T s ↔ (wired (visible ids) T s a).fresh x := by
  simp only [frame,List.mem_append,List.mem_range'_1,List.mem_map,wired,probe,visible]
  constructor
  · rintro (u|⟨i,t,rfl⟩)
    · by_cases e : x<T+s
      · exact .inl (by omega)
      exact .inr (.inl (by omega))
    exact .inr (.inr ⟨i,t,rfl⟩)
  rintro (_|_|⟨i,t,rfl⟩)
  · exact .inl (by omega)
  · exact .inl (by omega)
  exact .inr ⟨i,t,rfl⟩

def entries (E : Extension) (T K : Nat) (xs : Word) :=
  (xs.filter fun x => (E.parents x).any fun y => decide (y<T)).map (K+·)

theorem entryLaw {xs : Word} (u : ∀ i, i∈xs ↔ E.fresh i) :
    x∈entries E T K xs ↔ ∃ i, entry E T i ∧ x=K+i := by
  simp only [entries,List.mem_map,List.mem_filter,List.any_eq_true,decide_eq_true_eq,u,entry]
  exact exists_congr fun _ => and_congr_right fun _ => eq_comm

def stage (ids : Word) (T s a : Nat) :=
  route (wired (visible ids) T s a) T (cap T s)

def nodes (ids : Word) (T s a : Nat) (v : Word) :=
  let base := frame ids T s
  let k := cap T s
  entries (wired (visible ids) T s a) T k base ++ base ++ tips (k+k) v

theorem nodeLaw {v : Word} : x∈nodes ids T s a v ↔
    (grow (stage ids T s a) (cap T s+cap T s) v).fresh x := by
  simp only [nodes,List.mem_append,entryLaw (fun _ => frameLaw),frameLaw (a:=a),
    tips,List.mem_range'_1,grow,stage,route]
  rw [or_comm (a:=∃ _, _)]

theorem nodeCount {v : Word} : (nodes ids T s a v).length ≤
    2*(s+s+2+ids.length)+v.length := by
  simp only [nodes,List.length_append,entries,List.length_map,tips,List.length_range']
  have e : (frame ids T s).length=s+s+2+ids.length := by simp [frame]
  have y := List.length_filter_le (fun x => ((wired (visible ids) T s a).parents x).any
    fun y => decide (y<T)) (frame ids T s)
  omega

#print axioms nodeLaw
#print axioms nodeCount
end EmitGraph
end Envelope
