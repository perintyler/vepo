import HornStep
namespace Envelope
namespace Support
open Copies Binary Winners
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs : Word}
  {i j x n k B : Nat} {T U : Table}

open Competition

def weight (T : Table) (s : Word) (i : Nat) :=
  let cheap := s.filter fun x => (T x i).getD 0 = 1
  s ++ copies cheap (s.length-cheap.length)

theorem weightLaw (h : Valid H I T) (o : Over I s) (r : Common H s i)
    (u : ∀ x ∈ s, dist H x i ≤ 2) (b : s.length ≤ n) :
    s ⊆ weight T s i ∧ weight T s i ⊆ s ∧ (weight T s i).length ≤ limit n ∧
    ∀ x ∈ s, dist H x i = 1 → cost H (weight T s i) i <
      (weight T s i).length + (weight T s i).count x := by
  have cheap : (s.filter fun x => (T x i).getD 0 = 1) = low H i s := by
    apply List.filter_congr
    intro x m
    rw [h.costed _ (o x m) _ (r x m)]
  unfold weight
  rw [cheap]
  let a := low H i s
  let p := s.length-a.length
  change s ⊆ s++copies a p ∧ s++copies a p ⊆ s ∧ (s++copies a p).length ≤ limit n ∧
    ∀ x ∈ s, dist H x i = 1 → cost H (s++copies a p) i <
      (s++copies a p).length + (s++copies a p).count x
  have t : a.length ≤ s.length := List.length_filter_le ..
  have z : p+a.length=s.length := by unfold p;omega
  have h := totalCopies a p 0
  refine ⟨fun _ m => List.mem_append_left _ m,
    List.append_subset.mpr ⟨fun _ m => m,fun _ m => (lowMem.mp (h.2.2 m)).1⟩,?_,?_⟩
  · rw [List.length_append,h.1]
    have := splitBound (p:=p) (q:=a.length) (by omega : p+a.length≤n)
    omega
  intro x m e
  have t₁ : 1 ≤ s.count x := List.count_pos_iff.mpr m
  have t₂ : 1 ≤ a.count x := List.count_pos_iff.mpr (lowMem.mpr ⟨m,e⟩)
  have f := Nat.mul_le_mul_left p t₂
  have g : cost H s i + a.length ≤ 2*s.length := profile u
  rw [added,Competition.price,atOne (s:=a) (i:=i) (H:=H) (fun _ y => (lowMem.mp y).2),
    List.length_append,h.1,List.count_append,(totalCopies a p x).2.1]
  omega

theorem losslessOf (a : Flat I H) (b : Flat I G) (h : Valid H I T)
    (o : Over I s) (m : Mixed s) (r : Common H s i) (c : Common G (weight T s i) j)
    (f : Before (cost G (weight T s i) j) j (cost H (weight T s i) i) i) :
    Lossless H G i j s := by
  have u := interval a o m i r
  obtain ⟨sv,vs,_,z⟩ := weightLaw h o r (fun _ e => (u _ e).2) (Nat.le_refl _)
  have g : Common G s j := fun _ t => c _ (sv t)
  have y := interval b o m j g
  refine ⟨g,fun x t => ?_⟩
  have := u x t
  have := y x t
  apply Nat.le_of_not_gt
  intro no
  have := z x t (by omega)
  have := penaltyAt (G:=G) (j:=j) (x:=x) (v:=weight T s i)
    (fun _ e => (y _ (vs e)).1) (by omega)
  unfold Before at f;omega

def Separates (I : Nat → Prop) (H G : Row) (w : Word) (i : Nat) :=
  Over I w ∧ Mixed w ∧ Common H w i ∧ Denies H G w i

theorem sound (a : Flat I H) (b : Flat I G) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (r : Listed I G ids rs) (e : s = core T U ids rs i)
    (m : Mixed s) : Separates I H G (weight T s i) i ∧
      (weight T s i).length ≤ limit ids.length ∧ s ⊆ weight T s i ∧ weight T s i ⊆ s := by
  have small : s.Sublist (choices T ids i) := by rw [e];exact inside ..
  have len : (choices T ids i).length ≤ ids.length := List.length_filter_le ..
  obtain ⟨o,c⟩ := selected h l small.subset
  obtain ⟨sv,vs,sz,_⟩ := weightLaw h o c (fun _ t => (interval a o m i c _ t).2)
    (Nat.le_trans small.length_le len)
  refine ⟨⟨fun _ t => o _ (vs t),mixedUp m sv,fun _ t => c _ (vs t),?_⟩,sz,sv,vs⟩
  intro j t f
  have y := losslessOf a b h o m c t f
  have jmem := r.covers s o (size m) j y.1
  have step : ∀ x ∈ s, test T U rs i s x = true := by rw [e];exact settled _ len
  have eq (x) (u : x ∈ s) := (testLaw h g o c u).mp (step x u) j jmem y
  have z : cost G (weight T s i) j = cost H (weight T s i) i :=
    congrArg List.sum (List.map_congr_left (fun _ t' => (eq _ (vs t')).2))
  obtain ⟨x,q,_⟩ := m
  have := (eq x q).1
  unfold Before at f;omega

#print axioms sound

end Support
end Envelope
