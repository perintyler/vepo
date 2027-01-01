import WeightTight
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

variable (t : Tight q B i h z j)
include t

theorem rest (v : y∈ids) (r : a∈ForkExit.kept q B i) (f : ¬ForkExit.hit (ForkExit.base q B i) i a y)
    (s : b∈ForkExit.kept q B i) (d : b≠a) : ForkExit.hit (ForkExit.base q B i) i b y := by
  obtain ⟨u,du,m,k,e⟩ := select (ids:=ids.erase y) (w:=ForkExit.kept q B i)
    (fun x t => ¬ForkExit.hit (ForkExit.base q B i) i t x) (t.space.clean.erase y)
    (fun x _ => omitted t.space t.low t.sep x)
    (fun _ a _ b _ v e f => Classical.byContradiction fun d =>
      (meets t.space t.low t.sep (List.erase_subset a) (List.erase_subset b) d v).elim e f)
  have h : ∀ c∈u, ForkExit.hit (ForkExit.base q B i) i c y := by
    intro c g
    obtain ⟨x,l,o⟩ := e c g
    have neq : x≠y := fun q => t.space.clean.not_mem_erase (q ▸ l)
    exact (meets t.space t.low t.sep (List.erase_subset l) v neq (k g)).resolve_left o
  have n : (a::u).Nodup := List.nodup_cons.mpr ⟨fun g => f (h _ g),du⟩
  have p := exhaust n (List.cons_subset.mpr ⟨r,k⟩)
    (by rw [keptSize t,List.length_cons,m,List.length_erase_of_mem v];omega)
  exact h _ ((List.mem_cons.mp (p s)).resolve_left d)

#print axioms rest
end ForkWeight
end Envelope
