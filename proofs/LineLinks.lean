import TipsLaw
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

def parent (b x : Nat) : Word → Nat
  | [] => b
  | y::ys => if x=y then ys.headD b else parent b x ys

def Linked (E : Extension) (b : Nat) : Word → Prop
  | [] => True
  | x::xs => E.fresh x ∧ E.parents x=[xs.headD b] ∧ Linked E b xs

theorem build (d : w.Nodup) (f : ∀ i∈w, E.fresh i ∧ E.parents i=[parent b i w]) :
    Linked E b w := by
  induction w with
  | nil => trivial
  | cons i w ih =>
    obtain ⟨n,r⟩ := List.nodup_cons.mp d
    obtain ⟨p,q⟩ := f i (by simp)
    refine ⟨p,by simpa [parent] using q,ih r ?_⟩
    intro j h
    have z : j≠i := fun e => n (e ▸ h)
    simpa [parent,z] using f j (by simp [h])

theorem front : w.headD b=b ∨ w.headD b∈w := by
  cases w <;> simp

theorem readyChain (d : w.Nodup) (l : Linked E b w) (t : b∈u)
    (a : ∀ i∈w, i∉u) : Ready u (rows E w.reverse) := by
  induction w with
  | nil => trivial
  | cons i w ih =>
    obtain ⟨n,r⟩ := List.nodup_cons.mp d
    obtain ⟨_,p,q⟩ := l
    rw [List.reverse_cons]
    apply HistorySchedule.append (ih r q (fun _ h => a _ (by simp [h])))
    refine ⟨by simp [a i (by simp),n],?_,trivial⟩
    rw [p]
    intro j h
    obtain rfl := List.mem_singleton.mp h
    rcases front (w:=w) (b:=b) with e|e
    · exact List.mem_append.mpr (.inl (e.symm ▸ t))
    exact List.mem_append.mpr (.inr (List.mem_reverse.mpr e))

theorem earlier (r : Ready u (rows E w)) (p : i∈w) (q : j∈E.parents i) :
    j∈u ∨ (j∈w ∧ w.idxOf j<w.idxOf i) := by
  induction w generalizing u with
  | nil => simp at p
  | cons x w ih =>
    obtain ⟨_,t,e⟩ := r
    rcases List.mem_cons.mp p with rfl|h
    · exact .inl (t q)
    have z : i≠x := fun g => (distinctRows e).2 i h (by simp [g])
    rcases ih e h with a|⟨m,l⟩
    · rcases List.mem_append.mp a with c|c
      · exact .inl c
      obtain rfl := List.mem_singleton.mp c
      exact .inr ⟨by simp,by simp [List.idxOf_cons,Ne.symm z]⟩
    have y : x≠j := fun g => (distinctRows e).2 j m (by simp [g])
    exact .inr ⟨by simp [m],by simp [List.idxOf_cons,Ne.symm z,y,l]⟩

#print axioms build
#print axioms front
#print axioms readyChain
#print axioms earlier
end HistoryLine
end Envelope
