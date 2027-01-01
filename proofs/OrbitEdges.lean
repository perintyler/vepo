import Generated
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

variable {gs hs : Mask (I → I)} {ps qs : List (I → I)} {s : Frame I} {a : A}

def Fits (a : A) (k : Nat) (gs hs : Mask (I → I)) :=
  ∀ r, gs r → ∀ x, Sparse a k x → ∃ t, Built hs t ∧ x ∘ r=x ∘ t

theorem liftEdge (g : ∀ r, gs r → rearranges s r) (f : Fits a k gs hs)
    {x : I → A} (b : Sparse a k x) {r} (m : Built gs r) :
    ∃ t, Built hs t ∧ x ∘ r=x ∘ t := by
  induction m with
  | empty => exact ⟨id,.empty,rfl⟩
  | @step p r u v ih =>
    obtain ⟨q,d,e⟩ := ih
    have z : Sparse a k (x ∘ p) := by
      rw [bounded s,conserved (movesAll g u)]
      exact (bounded s).mp b
    obtain ⟨t,w,l⟩ := f r v _ z
    exact ⟨_,together d w,l.trans (congrArg (fun y => y ∘ t) e)⟩

theorem edgeIncluded (g : ∀ r, gs r → rearranges s r) (p : Lists gs ps) (q : Lists hs qs) :
    Fits a k gs hs ↔ ∀ x, Sparse a k x → outputs ps x ⊆ outputs qs x := by
  constructor
  · intro f x b y z
    obtain ⟨r,m,rfl⟩ := point.mp z
    obtain ⟨t,h,e⟩ := liftEdge g f b ((p _).mp m)
    exact point.mpr ⟨t,(q _).mpr h,e.symm⟩
  · intro h r m x b
    have w : Built gs r := Built.step (f:=id) .empty m
    have z := h x b (point.mpr ⟨_,(p _).mpr w,rfl⟩)
    obtain ⟨t,u,e⟩ := point.mp z
    exact ⟨t,(q _).mp u,e.symm⟩

theorem edges (a : A) (k : Nat) (cp : Closed s ps) (cq : Closed s qs)
    (p : Lists gs ps) (q : Lists hs qs) :
    Fits a k gs hs ∧ Fits a k hs gs ↔ Frequency A k ps qs := by
  have g (r) (m : gs r) := cp.moves r ((p _).mpr (Built.step (f:=id) .empty m))
  have h (r) (m : hs r) := cq.moves r ((q _).mpr (Built.step (f:=id) .empty m))
  rw [edgeIncluded g p q,edgeIncluded h q p,← orbitLaw a k cp cq]
  constructor
  · exact fun ⟨l,r⟩ x b _ => ⟨fun t => l x b t,fun t => r x b t⟩
  · exact fun e => ⟨fun x z y => (e x z y).mp,fun x z y => (e x z y).mpr⟩

#print axioms edges
end Orbit
end Menus

