import TollBound
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

theorem onlyRaw (s : Space ids B i h z j) (g : Setup ids x y i B)
    (l : B+k≤T) (t : k<h) (p : ForkExit.separates q B i h)
    (r : q.word.length≤ids.length+k+bonus i y) :
    ¬Exact (ForkExit.base q B i) (wide q x y B i k) q.word ∧
    Exact (ForkExit.base q B i) (wide q x y B i k) (ForkExit.kept q B i) ∧
    (misses (ForkExit.base q B i) i y q.word).length=ids.length := by
  have a : B≤T := by omega
  have b := (counts s a p).2
  have c := (positions s a p).2
  have u : Exact (ForkExit.base q B i) (wide q x y B i k) (ForkExit.kept q B i) := by
    apply Classical.byContradiction
    intro e
    have := needed s g l e
    have := enoughKept s a p y
    omega
  have v := (shift s g l t p).resolve_right (fun h => h u)
  have := needed s g l v
  have := enoughRaw s a p g.right
  exact ⟨v,u,by omega⟩

theorem interval (s : Space ids B i h z j) (l : B+(h-1)≤T) (v : y∈ids) :
    (∀ r : ForkDual.Sense ids T, decides r B i h →
       ids.length+max ids.length (h-1+bonus i y)≤r.ask.word.length) ∧
    (∃ r : ForkDual.Sense ids T, decides r B i h ∧
       r.ask.word.length=ids.length+max ids.length (h+1)) := by
  have a : B≤T := by omega
  refine ⟨?_,feasible s.toDomain a⟩
  intro r e
  have := limit s a _ v (tested s.toDomain a e)
  rwa [Nat.min_eq_left (show h-1≤T-B by omega)] at this

#print axioms onlyRaw
#print axioms interval
end ForkToll
end Envelope
