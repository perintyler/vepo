import RawCapMap
namespace Envelope
namespace HistoryRawCap
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

def Safe (k : Nat) (P : Policy) :=
  ∀ w, P w → width w≤k ∨ w.length≤k+1

theorem lift (s : Safe k P) (h : Checks k Q P) : Within k Q P := by
  apply HistoryInterface.lift
  rintro _ ⟨m,l,v,⟨b,w,p,t⟩,f,rfl⟩
  by_cases c : v=w
  · subst v; exact h _ p f m l
  obtain ⟨g,rfl⟩ := t.resolve_left c
  have z := List.length_filter_le g w.eraseDups
  have d : (w.eraseDups.filter g).length≤k := by
    rcases s _ p with a|a
    · exact Nat.le_trans z a
    have u : (w.eraseDups.filter g).Sublist w :=
      List.filter_sublist.trans (MaxKey.dedupSub _)
    exact Nat.le_of_lt_succ (Nat.lt_of_lt_of_le (Nat.lt_of_not_ge
      (fun e => c (u.eq_of_length_le e))) a)
  obtain ⟨u,q,r⟩ := force h p (HistoryShape.two b) z d
  exact ⟨u,q,generate m (positive m) (by simpa using r) (fun _ => rfl)⟩

theorem sufficient (s : Safe k P) : Within k Q P ↔ Checks k Q P :=
  ⟨required,HistoryRawCap.lift s⟩

#print axioms lift
#print axioms sufficient
end HistoryRawCap
end Envelope
