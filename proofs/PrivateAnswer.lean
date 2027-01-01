import PrivateCache
namespace Envelope
namespace PrivateQuery
open Copies Cells Pricing SignedFace
variable {m a i j k n x : Nat} {w : Word}

abbrev Reply := Nat → Nat → Prop
def reply (m a : Nat) (w : Word) : Reply :=
  fun i n => 2 ≤ w.length ∧ Best (data m a) w i n

theorem access (a b : Nat) : Reach (data m a) x i → Reach (data m b) x i := by
  rintro ⟨_,h,l,e,_⟩
  exact ⟨_,h,l,e,rfl⟩

theorem steady (e : j ≠ i) : Sum (data m 0) w j n ↔ Sum (data m i) w j n := by
  apply sameSum
  intro x r
  simp only [data,fee]
  grind

theorem slower (z : ∀ x ∈ w, x=0) (n : Nat) (h : Sum (data m i) w i n) :
    ∃ r, Sum (data m 0) w i r ∧ r ≤ n := by
  induction w generalizing n with
  | nil => exact ⟨_,h,Nat.le_refl _⟩
  | cons x w ih =>
    obtain rfl := z x (by simp)
    obtain ⟨a,b,⟨p,q,_,s⟩,v,rfl⟩ := h
    obtain ⟨r,g,t⟩ := ih (fun _ m => z _ (List.mem_cons_of_mem _ m)) _ v
    refine ⟨2+r,⟨2,r,⟨p,q,.inl rfl,by simp [fee,(Nat.ne_of_gt p).symm]⟩,g,rfl⟩,?_⟩
    simp [fee] at s
    omega

theorem other (p : Best (data m 0) w j n) (e : j ≠ i) :
    Best (data m i) w j n := by
  refine ⟨(steady e).mp p.1,fun d r h => ?_⟩
  by_cases z : d=i
  · subst d
    have only : ∀ x ∈ w, x=0 := by
      intro x u
      obtain ⟨_,_,_,a,_⟩ := common p.1 x u
      obtain ⟨_,_,_,b,_⟩ := common h x u
      omega
    obtain ⟨a,b,c⟩ := slower only _ h
    have := p.2 _ _ b
    unfold Before at *
    omega
  exact p.2 _ _ ((steady z).mpr h)

theorem insulated (z : ¬∃ n, reply m 0 w i n) : reply m 0 w = reply m i w := by
  funext j n
  apply propext
  constructor
  · rintro ⟨l,p⟩
    exact ⟨l,other p (fun e => z ⟨_,l,e ▸ p⟩)⟩
  rintro ⟨l,p⟩
  have t : Common (data m 0) w j := fun _ y => access i 0 (common p.1 _ y)
  obtain ⟨d,r,b⟩ := attain (realize t)
  have g := other (i:=i) b (fun e => z ⟨_,l,e ▸ b⟩)
  obtain ⟨rfl,rfl⟩ := unique g p
  exact ⟨l,b⟩

#print axioms insulated
end PrivateQuery
end Envelope
