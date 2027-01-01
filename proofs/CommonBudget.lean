import CommonOrbit
namespace Envelope
namespace CommonList
open Histogram Occupancy.Batch
variable {Q R X : Type} {F G : Nat → X} {m i j : Nat}

def Varies (m : Nat) (F : Nat → X) :=
  ∃ i, Scalar.privateID m i ∧ ∃ j, Scalar.privateID m j ∧ F i≠F j

def Works (m : Nat) (f : Nat → Q → R) (S : (Nat → X) → Prop) (qs : List Q) :=
  ∀ G, S G → Classes.Identifies m f G qs

theorem splitPair (h : Varies m F) (a : Scalar.privateID m i)
    (_b : Scalar.privateID m j) (u : i≠j) : ∃ G, Orbit m F G ∧ G i≠G j := by
  by_cases e : F i=F j
  · obtain ⟨k,p,l,q,t⟩ := h
    have z : ∃ r, Scalar.privateID m r ∧ F r≠F j := by
      by_cases v : F k=F j
      · exact ⟨l,q,by grind⟩
      exact ⟨k,p,v⟩
    obtain ⟨r,v,w⟩ := z
    have d : j≠r := by grind
    exact ⟨_,exchanged F a v (by grind),by simp [swap,Ne.symm u,d,w]⟩
  exact ⟨F,List.Perm.refl _,e⟩

theorem listLaw {S : (Nat → X) → Prop} (h : Varies m F)
    (p : ∀ G, Orbit m F G → S G) (f : Nat → Q → R) (qs : List Q) :
    Works m f S qs ↔ Guaranteed.Identifies m f qs := by
  constructor
  · intro g
    apply (Guaranteed.distance _ _).mpr
    intro i a j b u
    obtain ⟨G,r,t⟩ := splitPair h a b u
    exact (Classes.distance _ _).mp (g G (p G r)) i a j b t
  rintro ⟨d,v⟩ G _
  exact ⟨G ∘ d,fun i a w r => congrArg G (v i a w r)⟩

def Forecast [DecidableEq X] (m : Nat) (F G : Nat → X) :=
  ∀ b, occupancy (outputs m F) b=occupancy (outputs m G) b

theorem robust {S : (Nat → X) → Prop} (h : Varies m F)
    (p : ∀ G, Orbit m F G → S G) (k : Nat) :
    (∃ qs, Works m (Target.observe m) S qs ∧ qs.length≤k) ↔ Guaranteed.cost m ≤ k := by
  simp only [listLaw h p,Guaranteed.optimum]

theorem allDraws [DecidableEq X] (h : Varies m F) (k : Nat) :
    (∃ qs, Works m (Target.observe m) (Forecast m F) qs ∧ qs.length≤k) ↔
    Guaranteed.cost m ≤ k := robust h (fun _ v => invariant v) k

#print axioms listLaw
#print axioms allDraws
end CommonList
end Envelope
