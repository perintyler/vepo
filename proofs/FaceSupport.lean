import CompetitionLaw
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

theorem restrict : Faces H I u i j ↔ Common H u j ∧
    Live H (fun x => I x ∧ Reach H x j) u i := by
  constructor
  · rintro ⟨w,o,p,q⟩
    exact ⟨(join.mp q).1,w,fun x m => ⟨o x m,(join.mp q).2 x m⟩,p⟩
  rintro ⟨f,w,o,p⟩
  exact ⟨w,fun x m => (o x m).1,p,join.mpr ⟨f,fun x m => (o x m).2⟩⟩

theorem subFaces (a : Over I u) (s : v ⊆ u) (p : Faces H I u i j) :
    Faces H I v i j := by
  obtain ⟨h,t⟩ := restrict.mp p
  exact restrict.mpr ⟨fun x m => h x (s m),fewer (fun x m => ⟨a x m,h x m⟩) s t⟩

theorem subEdge (a : Over I u) (s : v ⊆ u) (e : Edge H I u i j) : Edge H I v i j :=
  ⟨subFaces a s e.1,subFaces a s e.2⟩

theorem oneSide (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (s : u ⊆ v) :
    OldOnly H I u v ↔ (∀ i, Live H I u i ↔ Live H I v i) ∧
    ∀ i j, Edge H I u i j → EqualAt H u v i j := by
  rw [exactLaw a b l g]
  exact ⟨fun h => ⟨h.1,fun i j e => h.2 i j (.inl e)⟩,
    fun h => ⟨h.1,fun i j e => h.2 i j (e.elim id (subEdge b s))⟩⟩

theorem shared (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (s : u ⊆ v) (r : v ⊆ u) :
    OldOnly H I u v ↔ ∀ i j, Edge H I u i j → EqualAt H u v i j := by
  rw [oneSide a b l g s,Residual.sameSupport a b s r]
  simp

#print axioms restrict
#print axioms oneSide
#print axioms shared
end Competition
end Envelope
