import SuffixTerms
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {f : Bits → Int} {i j : Nat} {vs : List Nat} {x y : Bits} {tag : Nat → Nat}

theorem noCross {p : Term} (h : Within vs tag p) (d : tag i≠tag j) (x : Bits) :
    mixed p.2 i j x=0 := by
  unfold mixed
  by_cases e : tag p.1=tag i
  · have q (a : Bool) : p.2 (corner i j a false x)=p.2 (corner i j a true x) := by
      apply h
      intro k _ g
      have : k≠j := fun b => d (e.symm.trans (g.trans (congrArg tag b)))
      simp [corner,this]
    rw [q,q]
    omega
  have q (b : Bool) : p.2 (corner i j false b x)=p.2 (corner i j true b x) := by
    apply h
    intro k _ g
    have : k≠i := fun a => e (g.trans (congrArg tag a))
    simp [corner,this]
  rw [q,q]
  omega

theorem necessary (a : Additive vs f tag) : Respects vs f tag := by
  obtain ⟨c,ps,h,g⟩ := a
  intro i _ j _ d x
  have u (us : List Term) (l : ∀ p∈us, Within vs tag p) : mixed (combine us) i j x=0 := by
    induction us with
    | nil => simp [combine,mixed]
    | cons p us ih =>
      have q := noCross (l _ List.mem_cons_self) d x
      specialize ih (fun z m => l z (List.mem_cons_of_mem _ m))
      simp only [mixed,combine,List.map_cons,List.sum_cons] at *
      omega
  have z := u ps h
  simp only [mixed,g] at z ⊢
  omega

theorem additiveLaw (s : Supported vs f) : Additive vs f tag ↔ Respects vs f tag :=
  ⟨necessary,sufficient s⟩

theorem energySupport (t : Word) (ss : List Site) : Supported (ss.map Site.i) (energy t ss) := by
  intro x y h
  have e : render ss x=render ss y := by
    induction ss with
    | nil => rfl
    | cons s ss ih =>
      rw [renderStep,renderStep,h s.i (by simp),ih (fun k m => h k (by simp [m]))]
  rw [energy,energy,e]

#print axioms additiveLaw
end Residual
end Alignment
end CutModel
