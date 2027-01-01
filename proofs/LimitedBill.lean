import LimitedCount
namespace Envelope
namespace ForkLimited
open RankedFork AuditWalk ForkClass ForkHorizon
variable {ids w hs : Word} {es : Edges} {a b x y z c d i B h k m n : Nat} {tests : List Word}

theorem allAsk (p : Nat → Bool) (t : 2≤k) : (ask x y k).all p=(p x && p y) := by
  rw [Bool.eq_iff_iff,List.all_eq_true,Bool.and_eq_true]
  simp only [ask,supports t]
  grind

theorem trim (p : Nat → Bool) (t : 2≤k) :
    (panel k ids).filter (fun w => w.all p) = panel k (ids.filter p) := by
  induction ids with
  | nil => simp [panel]
  | cons x ids ih =>
    rw [panel,List.filter_append,ih]
    have f : ∀ x y, (ask x y k).all p=(p x && p y) := fun _ _ => allAsk p t
    have nils : ids.filter (fun _ => false)=[] := by simp [List.filter_eq_nil_iff]
    cases e : p x <;> by_cases b : k=2 <;>
      simp [e,panel,batch,List.filter_map,Function.comp_def,
        f,b,nils,show k=2 → ∀ x y, (ask x y 2).all p=(p x && p y) from
          fun _ _ _ => allAsk p (Nat.le_refl 2)]

theorem partition (p : Word → Bool) (ws : List Word) :
    (ws.filter p).length + (ws.filter (fun w => !p w)).length=ws.length := by
  induction ws with
  | nil => simp
  | cons x xs ih =>
    cases e : p x <;> simp [e] <;> omega

def fee (ids : Word) (i h k : Nat) :=
  let m := (group ids i h k).length
  cost k ids.length - cost k m + cost 2 m

theorem bill (t : 2≤k) :
    (schedule ids i h k).length = fee ids i h k := by
  have z := partition (fun w => w.all (short i h k)) (panel k ids)
  rw [trim _ t,price,price] at z
  dsimp only [fee,schedule,group]
  rw [List.length_append,price]
  omega

theorem budget (d : ids.Nodup) (m : Many (visible ids)) (u : Below (visible ids) B)
    (v : i∉ids) (r : i<B) (t : 2≤k) (l : 1≤h) :
    (∃ tests, Certifies ids B i h k tests ∧ tests.length≤n) ↔ fee ids i h k≤n := by
  rw [←bill t]
  exact ⟨fun ⟨_,s,a⟩ => Nat.le_trans (optimal d u v r t l s) a,
    fun a => ⟨_,sufficient d m t v r,a⟩⟩

#print axioms bill
#print axioms budget
end ForkLimited
end Envelope
