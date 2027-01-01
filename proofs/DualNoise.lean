import DualFork
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ReplyCost
variable {f e : Nat}

structure Sense (ids : Word) (T : Nat) where
  ask : Question ids T
  bit : Edges → Bool
  faithful : ∀ es gs, Same (Path ask.ext (expose ids es)) (Path ask.ext (expose ids gs))
    ask.word → bit es=bit gs

def jointQ (s : Domain ids B i h) (_l : B≤T) : Question ids T := by
  let w := tags ids T (h+1)
  refine ⟨build ids w T,raw ids w T,legal,late,over,?_⟩
  have := ForkPool.many s.many
  simp [raw];omega

noncomputable def joint (s : Domain ids B i h) (l : B≤T) : Sense ids T := by
  classical
  refine ⟨jointQ s l,fun es => decide (call ids B i T (h+1) es),?_⟩
  intro es gs p
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq,decide_eq_true_eq]
  have q : Same (Path (build ids (tags ids T (h+1)) T) (expose ids es))
      (Path (build ids (tags ids T (h+1)) T) (expose ids gs)) (raw ids (tags ids T (h+1)) T) := p
  exact and_congr ⟨fun e => q.1.symm.trans e,fun e => q.1.trans e⟩ (and_congr
    (forall_congr' fun c => iff_congr (q.2.1 c) Iff.rfl)
    (forall_congr' fun c => iff_congr (q.2.2 c) Iff.rfl))

def solves (ids : Word) (B i h T f e n : Nat) (t : Tree (Sense ids T)) :=
  ∀ es, admissible ids i h T es → ∀ x : Bool, (x=true ↔ InClass ids B i es) →
    safe (fun q => q.bit es) x t f e n

theorem noise (s : Domain ids B i h) (l : B≤T) :
    ((∃ t, solves ids B i h T f e n t) ↔ 2*f+e+1≤n) ∧
    ((∃ t qs, Fixed t qs ∧ solves ids B i h T f e n t) ↔ 2*f+e+1≤n) := by
  have low : ∀ t, solves ids B i h T f e n t → 2*f+e+1≤n := by
    intro t v
    obtain ⟨a,b⟩ := baseline s l
    obtain ⟨c,d⟩ := ForkOne.emptyCase s l
    have := pair (v _ a true (by simp [b])) (v _ c false (by simp [d]))
    omega
  have go : 2*f+e+1≤n → solves ids B i h T f e n (batch f e [joint s l] true) := by
    intro k es a x p
    have b : (joint s l).bit es=x := by
      apply Bool.eq_iff_iff.mpr
      rw [p,←dagCall s a.2 l (fitsOfSmall a.1)]
      classical
      simp [joint]
    have q := fixedLaw (r:=fun q : Sense ids T => q.bit es) (qs:=[joint s l])
      (x:=true) (f:=f) (e:=e)
    simp only [List.all_cons,List.all_nil,Bool.and_true,Bool.true_and,b,List.length_cons,
      List.length_nil] at q
    exact relax q (Nat.le_refl _) (Nat.le_refl _) (by omega)
  exact ⟨⟨fun ⟨_,u⟩ => low _ u,fun k => ⟨_,go k⟩⟩,
    ⟨fun ⟨_,_,_,u⟩ => low _ u,fun k => ⟨_,_,scheduled,go k⟩⟩⟩

#print axioms gap
#print axioms noise
end ForkDual
end Envelope
