import ShallowPrices
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}

def exampleWord (d : Nat) := if d=2 then [0,1,1,1] else [0,1,1,1,2,2]

theorem witness (h : Small d) : Over (· < d) (exampleWord d) ∧
    (exampleWord d).length = 2*d ∧ Picks (tiny d true) (exampleWord d) 6 := by
  have o : Over (· < d) (exampleWord d) := by
    rcases h with rfl|rfl <;> simp [Over,exampleWord]
  have y : (exampleWord d).length = 2*d := by rcases h with rfl|rfl <;> decide
  have e : 0 ∈ exampleWord d := by rcases h with rfl|rfl <;> decide
  have p : (exampleWord d).count 0=1 ∧ (exampleWord d).count 1=3 ∧
    (exampleWord d).count 2=2*(d-2) := by rcases h with rfl|rfl <;> decide
  obtain ⟨_,z,r,f⟩ := prices h o
  refine ⟨o,y,(pick (by unfold Small at h;omega)).mpr ⟨(viable h o).2.2,?_⟩⟩
  intro j t
  obtain ⟨k,q⟩ := t 0 e
  have g : j=0 ∨ j=3 ∨ j=6 := by unfold tiny at q;grind
  unfold Small at h
  rcases g with rfl|rfl|rfl
  · left;omega
  · left;split at r <;> omega
  exact .inr ⟨rfl,Nat.le_refl _⟩

theorem exactTiny (h : Small d) :
    ExactTo (· < d) (tiny d true) (tiny d false) n ↔ n < 2*d := by
  rw [drop h,retainedTo]
  constructor
  · intro t
    obtain ⟨o,e,p⟩ := witness h
    exact Nat.lt_of_not_ge (fun a => t _ o (by omega) _ p rfl)
  rintro r w o m c p rfl
  have := need h o p
  omega

theorem tinyLaw (h : Small d) :
    SameTo (· < d) (tiny d true) (tiny d false) n ↔ n < bound d := by
  have e : bound d = 2*d := by rcases h with rfl|rfl <;> decide
  rw [e]
  constructor
  · intro t
    by_cases a : 2 ≤ n
    · exact (exactTiny h).mp ((boundedLaw (roof h _) (roof h _) a).mp t).2
    unfold Small at h;omega
  intro l
  refine sufficesTo ?_ ((exactTiny h).mpr l)
  rw [drop h]
  intro x y _ iy
  unfold Small at h
  exact ⟨fun ⟨k,t⟩ => ⟨k,by omega,t⟩,fun ⟨k,t⟩ => ⟨k,t.2⟩⟩

theorem large (h : 4 ≤ d) : bound d = limit d := by
  have := Nat.mul_le_mul_left d h
  unfold bound limit;omega

theorem sharp (l : 2 ≤ d) :
    ∃ H G B, Bound (· < d) H B ∧ Bound (· < d) G B ∧ Two (· < d) H ∧ Two (· < d) G ∧
    ∀ n, SameTo (· < d) H G n ↔ n < bound d := by
  by_cases a : 4 ≤ d
  · refine ⟨_,_,_,Binary.bounded (d/2) d true,Binary.bounded (d/2) d false,
      antichain (flat ..),antichain (flat ..),fun n => ?_⟩
    rw [large a,Binary.sharp l]
  have h : Small d := by unfold Small;omega
  exact ⟨_,_,_,roof h true,roof h false,shallow h true,shallow h false,fun _ => tinyLaw h⟩

#print axioms witness
#print axioms tinyLaw
#print axioms sharp

end Shallow
end Envelope
