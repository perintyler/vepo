import AttachLaw
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

def twice (H : Row) : Row := fun x c n => ∃ k, H x c k ∧ n=k+k

theorem scaleSum : Sum (twice H) w c n ↔ ∃ k, Sum H w c k ∧ n=k+k := by
  induction w generalizing n with
  | nil => simp [Sum]
  | cons a w ih =>
    constructor
    · rintro ⟨_,_,⟨j,p,rfl⟩,q,rfl⟩
      obtain ⟨l,t,rfl⟩ := ih.mp q
      exact ⟨j+l,⟨j,l,p,t,rfl⟩,by omega⟩
    rintro ⟨_,⟨j,l,p,t,rfl⟩,rfl⟩
    exact ⟨j+j,l+l,⟨j,p,rfl⟩,ih.mpr ⟨l,t,rfl⟩,by omega⟩

theorem scaleBest : Best (twice H) w c n ↔ ∃ k, Best H w c k ∧ n=k+k := by
  constructor
  · rintro ⟨s,b⟩
    obtain ⟨k,t,rfl⟩ := scaleSum.mp s
    refine ⟨k,⟨t,fun d m u => ?_⟩,rfl⟩
    have := b d _ (scaleSum.mpr ⟨_,u,rfl⟩)
    unfold Before at *;omega
  rintro ⟨_,⟨s,b⟩,rfl⟩
  refine ⟨scaleSum.mpr ⟨_,s,rfl⟩,fun d m u => ?_⟩
  obtain ⟨k,t,rfl⟩ := scaleSum.mp u
  have := b d k t
  unfold Before at *;omega

theorem scaleSee (p : Paint) : Agree H (twice H) w p p := by
  intro b
  constructor
  · rintro ⟨d,⟨l,m,t⟩,e⟩
    exact ⟨d,⟨l,m+m,scaleBest.mpr ⟨_,t,rfl⟩⟩,e⟩
  rintro ⟨d,⟨l,m,t⟩,e⟩
  obtain ⟨k,u,_⟩ := scaleBest.mp t
  exact ⟨d,⟨l,k,u⟩,e⟩

theorem blind (sh : Separate I H E) (sg : Separate I (twice H) E) (b : Narrow E 1) :
    Picks (Path E H) w c ↔ Picks (Path E (twice H)) w c := by
  let p : Paint := fun d => decide (d=c)
  have tr : Agree (Path E H) (Path E (twice H)) w p p :=
    fun _ => ⟨unaryForward b sh sg (fun _ _ => rfl) (fun _ _ => scaleSee p),
      unaryForward b sg sh (fun _ _ => rfl) (fun _ _ t => (scaleSee p t).symm)⟩
  simpa [See,p] using tr true

#print axioms blind
end Attached
end Envelope
