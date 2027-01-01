import PivotFocus
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}

theorem ordinary (p : ∀ z ∈ w, 1 ≤ dist H z i ∧ dist H z i ≤ 2)
    (q : ∀ z ∈ w, 1 ≤ dist G z j ∧ dist G z j ≤ 2)
    (m : x ∈ w) (sub : v ⊆ w) (r : ∀ z ∈ v, dist H z i=1)
    (t : ∀ z ∈ w, z≠x → dist H z i=1 → 2 ≤ v.count z)
    (a : Before (cost G (x::v) j) j (cost H (x::v) i) i) :
    Before (cost G w j) j (cost H w i) i := by
  apply persist (List.cons_subset.mpr ⟨m,sub⟩) _ a
  intro z e
  have h := p z e
  have g := q z e
  apply Nat.le_of_not_gt
  intro no
  change Before (dist G x j + cost G v j) j (dist H x i + cost H v i) i at a
  rw [atOne r] at a
  have l := p x m
  have k := q x m
  have u := penaltyAt (x:=z) (j:=j) (G:=G) (v:=v)
    (fun _ f => (q _ (sub f)).1) (by omega)
  unfold Before at a
  by_cases d : z=x
  · subst z;omega
  have := t z e d (by omega)
  omega

theorem anchored (a : Two I H) (b : Two I G) (o : Over I w) (m : x ∈ w)
    (c : Common H w x) (g : Common G w x) (D : w.eraseDups.length ≤ d)
    (l : 2*d ≤ n) (l₀ : 4 ≤ n) (t : ExactTo I H G n) :
    Improves H G w := by
  intro i k s
  have f := common s
  by_cases z : i=x
  · subst i
    have eq (y) (p : y ∈ w) := (visible a b l₀ t (o y p) (o x m) (c y p)).2
    have y : cost G w x = cost H w x := congrArg List.sum (List.map_congr_left eq)
    exact liftAt s g (.inr ⟨y,Nat.le_refl _⟩)
  have p := regular a o f (pivot a o m c f z)
  by_cases u : ∀ y ∈ w, dist G y x ≤ dist H y i
  · obtain ⟨e,r⟩ := weak u
    have h := Prefix.distIs (b.unit.refl x (o x m)) (fun _ _ => Nat.zero_le _)
    have : cost G w x ≠ cost H w i := fun q => by
      have := r q x m
      have := p x m
      omega
    exact liftAt s g (.inl (by omega))
  have ex : ∃ y ∈ w, dist H y i < dist G y x := by
    exact Classical.byContradiction fun no => u (fun y e => Nat.le_of_not_gt (fun r => no ⟨y,e,r⟩))
  obtain ⟨y,e,h⟩ := ex
  have := p y e
  have := b.cap y x (o y e) (g y e)
  have ne : y ≠ x := fun d => by
    subst y
    have := Prefix.distIs (b.unit.refl x (o x m)) (fun _ _ => Nat.zero_le _)
    omega
  obtain ⟨v,sub,len,cap,nv,count,r,big⟩ := focus (H:=H) (i:=i) m ne e (by omega) D
  have inc : x::v ⊆ w := List.cons_subset.mpr ⟨m,sub⟩
  obtain ⟨j,cj,yj⟩ := matchAt (t _ (fun _ y => o _ (inc y)) (by simp;omega)
    (Nat.le_trans cap l)) (i:=i) (fun _ q => f _ (inc q))
  have gw := lift b o m g (cj x (by simp))
  have diff : j ≠ x := by
    intro eq
    subst j
    have := anchorLoses b g (y:=y) (by omega) (p x m).2 sub nv count r
    unfold Before at yj;omega
  exact liftAt s gw (ordinary p (regular b o gw (pivot b o m g gw diff)) m sub r big yj)

#print axioms anchored

end Shallow
end Envelope
