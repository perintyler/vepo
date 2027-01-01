import Certainty
namespace Envelope
namespace Pending
namespace SeparateWinners

def core (x : Nat) := x<3
def blank : Edge := fun _ _ => False

theorem still {x y n} (a : Walk blank x y n) : x=y ∧ n=0 := by
  cases a with
  | stay => exact ⟨rfl,rfl⟩
  | next e _ => exact False.elim e

theorem instanceOK : Partial core core blank :=
  ⟨⟨3,fun _ a => a⟩,fun _ _ h => False.elim h,fun _ a => a,
    fun _ _ r => Nat.succ_ne_zero _ (still r).2⟩

theorem stepOrStay {x y z n} (a : Walk (star blank core z) x y n) :
    (x=y ∧ n=0) ∨ (y=z ∧ n=1) := by
  rcases firstEdge a with h|⟨_,_,_,p,_,_,q,e⟩
  · exact .inl (still h)
  · have := (still p).2
    obtain ⟨h,j⟩ := still q
    exact .inr ⟨h.symm,by omega⟩

theorem pick {x y z} (ix : core x) (iy : core y) (a : x≠z) (b : y≠z) (c : x≠y) :
    Picks (Walk (star blank core z)) [x,y] z := by
  have l : Walk (star blank core z) x z 1 :=
    direct ix (fun ⟨_,h⟩ => a (still h).1.symm)
  have r : Walk (star blank core z) y z 1 :=
    direct iy (fun ⟨_,h⟩ => b (still h).1.symm)
  refine ⟨by simp,2,⟨1,1,l,⟨1,0,r,rfl,rfl⟩,rfl⟩,?_⟩
  rintro d m ⟨_,_,s,⟨_,t,p,h,e⟩,f⟩
  change t=0 at h
  have u := stepOrStay s
  have v := stepOrStay p
  unfold Before
  omega

theorem conflict :
    (∃ G, Completion core core blank G ∧ Picks (Walk G) [0,1] 2) ∧
    (∃ G, Completion core core blank G ∧ Picks (Walk G) [0,2] 1) ∧
    ¬ ∃ G, Completion core core blank G ∧ Picks (Walk G) [0,1] 2 ∧ Picks (Walk G) [0,2] 1 := by
  refine ⟨⟨_,legal instanceOK 2,pick (by exact Nat.zero_lt_succ _) (by unfold core; decide)
    (by decide) (by decide) (by decide)⟩,
    ⟨_,legal instanceOK 1,pick (by unfold core; decide) (by unfold core; decide)
    (by decide) (by decide) (by decide)⟩,?_⟩
  rintro ⟨G,c,⟨_,_,⟨_,_,_,⟨_,_,p,_,_⟩,_⟩,_⟩,⟨_,_,⟨_,_,_,⟨_,_,q,_,_⟩,_⟩,_⟩⟩
  cases p with
  | next e r => exact c.acyclic _ _ (.next e (chain r q))
#print axioms conflict
end SeparateWinners
end Pending
end Envelope
