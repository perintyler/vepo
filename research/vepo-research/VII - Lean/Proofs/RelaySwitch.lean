import RelayCosts
namespace Envelope
namespace Arms
variable {B j r u d x c n M q : Nat}

theorem relaySwitch (b : 2 < B) (p : 2 ≤ j) (g : 0 < r) (h : u ≤ r)
    (lo : (r+1)*d+(r-u) < r*j) (hi : r*j < (r+1)*(d+1)+(r-u)) :
    Picks (Path (relay B j r u) (arms d)) (stars B j r) 2 ∧
    Picks (Path (relay B j r u) (arms (d+1))) (stars B j r) 0 := by
  obtain ⟨_,s,l⟩ := relayCosts b p g h d
  obtain ⟨t,_,v⟩ := relayCosts b p g h (d+1)
  have len : 2 ≤ (stars B j r).length := by simp [stars,ports];omega
  have e : (r+1)*(d+1)=(r+1)*d+(r+1) := Nat.mul_succ _ _
  have f : (r+1)*(d+1+1)=(r+1)*(d+1)+(r+1) := Nat.mul_succ _ _
  refine ⟨⟨len,_,s,fun i k q => ?_⟩,len,_,t,fun i k q => ?_⟩
  · have := l i k q
    unfold Before
    omega
  · have := v i k q
    unfold Before
    omega

theorem relayFit (a : 0 < d) (g : 0 < r) (h : EnoughF d (r+1) M q) (few : q < r) :
    ∃ j, 2 ≤ j ∧ r+1+j ≤ M ∧ (r+1)*d+(r-(q-1)) < r*j ∧
      r*j < (r+1)*(d+1)+(r-(q-1)) := by
  have pos := h.2.1
  have req := h.2.2 (by omega)
  rw [Nat.add_sub_cancel,Nat.mul_comm r] at req
  let k := (r+1)*d+(r-(q-1))
  have l := (Nat.div_lt_iff_lt_mul g).mpr (show k < (M-(r+1))*r by unfold k;omega)
  have t := h.1.1
  have left := Nat.lt_mul_div_succ k g
  refine ⟨k/r+1,?_,by omega,left,?_⟩
  · have y := Nat.mul_le_mul_left (r+1) a
    rw [Nat.mul_one] at y
    have lt : r*1 < r*(k/r+1) := by rw [Nat.mul_one]; unfold k at *;omega
    exact Nat.lt_of_mul_lt_mul_left lt
  have z := Nat.mul_div_le k r
  have eq : k = (r+1)*d+(r-(q-1)) := rfl
  rw [Nat.mul_succ,Nat.mul_succ]
  omega

def Limited (d m M q : Nat) (property : Extension → Prop) :=
  ∃ E, Legal tips E ∧ Size E M ∧ Forks E q ∧ property E ∧
    Separate tips (history d) E ∧ Separate tips (history (d+1)) E ∧
    ∃ w, Over (fun x => tips x ∨ E.fresh x) w ∧
      (maxima (Path E (history d)) w).length=m ∧
      ¬ ∀ c, Picks (Path E (history d)) (maxima (Path E (history d)) w) c ↔
        Picks (Path E (history (d+1))) (maxima (Path E (history (d+1))) w) c

theorem exhibit {E : Extension} (a : 0 < d) (big : 2 < B) (bd : bound (d+1) ≤ B)
    (len : r+1+j ≤ M) (shape : E.fresh = (fan B j r).fresh)
    (l : Legal tips E) (gate : Forks E q) (bin : Binary E)
    (free : ∀ i, Free (Path E (arms i)) (stars B j r))
    (sw : Picks (Path E (arms d)) (stars B j r) 2 ∧
      Picks (Path E (arms (d+1))) (stars B j r) 0) :
    Limited d (r+1) M q Binary := by
  have avoid {i : Nat} (v : 0 < i) (h : bound i ≤ B) : Separate tips (history i) E := by
    refine ⟨?_,fun x z n p => ⟨p.1,?_⟩⟩
    · rw [shape]
      exact (fanSep (d:=i) big).1
    rw [shape]
    exact fun z => Nat.not_le_of_gt ((bounded v).row _ _ _ p).2 (Nat.le_trans h z.1)
  have s := avoid a (by unfold bound at *;omega)
  have t := avoid (i:=d+1) (by omega) bd
  have o : Over (fun x => tips x ∨ E.fresh x) (stars B j r) := by
    rw [shape]
    exact fun _ y => .inr (inStar y).2
  obtain ⟨xs,u,h⟩ := size B (j+r)
  have v := compare a l s o
  have y := compare (by omega) l t o
  refine ⟨_,l,⟨xs,by omega,by rw [shape];exact h⟩,gate,bin,s,t,_,o,?_,?_⟩
  · rw [v.1,fixedMax (free _)]
    simp [stars,ports]
  intro eq
  have z := (v.2.2 2).symm.trans ((eq 2).trans (y.2.2 2))
  rw [fixedMax (free _),fixedMax (free _)] at z
  obtain ⟨left,_,_,right⟩ := sw
  obtain ⟨_,_,winner⟩ := z.mp left
  have := (unique winner right).1
  omega

theorem forkUpper (a : 0 < d) (g : 0 < r) (h : EnoughF d (r+1) M q) :
    Limited d (r+1) M q Binary := by
  let B := bound (d+1)
  have big : 2 < B := by unfold B bound;omega
  by_cases few : q < r
  · obtain ⟨j,p,len,lo,hi⟩ := relayFit a g h few
    have pos := h.2.1
    have gate : Forks (relay B j r (q-1)) q := by
      simpa [Nat.sub_add_cancel pos] using relayForks B j r (q-1)
    exact exhibit (E:=relay B j r (q-1)) a big (Nat.le_refl _) len rfl (relayLegal big p) gate
      (relayBinary _ _ _ _) (fun _ => relayFree big p)
      (relaySwitch big p g (by omega : q-1 ≤ r) lo hi)
  obtain ⟨j,p,len,lo,hi⟩ := fit h.1 g
  obtain ⟨xs,t,f⟩ := fanForks B j r
  exact exhibit (E:=fan B j r) a big (Nat.le_refl _) len rfl (fanLegal big p)
    ⟨xs,by omega,f⟩ (fanBinary _ _ _) (fun _ => fanFree big p) (fanSwitch big p g lo hi)

#print axioms forkUpper
end Arms
end Envelope
