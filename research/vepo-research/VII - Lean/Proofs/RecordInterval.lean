import RecordPadding
namespace CutModel
namespace Alignment
open Records

def possibleScore (i j m n o d f : Nat) (z : Int) :=
  ∃ t l a p w b q r : Word,
    l.length=i ∧ a.length=j ∧ p.length=m ∧ w.length=n ∧ b.length=o ∧ q.length=d ∧ r.length=f ∧
      advantage t l a p w b q r=z

theorem arm (i j m n o d f k : Nat) (a : k≤j+m) (b : k≤o+d) (c : k≤m+i) (h : k≤o+f) :
    possibleScore i j m n o d f k := by
  refine ⟨goal k,pad i (ys (k-m)),pad j (xs (k-m)),pad m (ys (k-(k-m))),
    pad n [],pad o (xs (k-(k-o))),pad d (ys (k-o)),pad f (xs (k-o)),?_,?_,?_,?_,?_,?_,?_,?_⟩
  all_goals first | (rw [padAdvantage,witness k _ _ (by omega) (by omega)]) |
    (simp [pad,ys,xs] <;> omega)

theorem swap (i j m n o d f : Nat) (z : Int) (e : possibleScore i j m n o d f z) :
    possibleScore i m j n d o f z := by
  obtain ⟨t,l,a,p,w,b,q,r,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl⟩ := e
  exact ⟨t,l,p,a,w,q,b,r,rfl,rfl,rfl,rfl,rfl,rfl,rfl,by unfold advantage;omega⟩

theorem negate (i j m n o d f : Nat) (z : Int) (e : possibleScore i j m n o d f z) :
    possibleScore i j m n d o f (-z) := by
  obtain ⟨t,l,a,p,w,b,q,r,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl⟩ := e
  exact ⟨t,l,a,p,w,q,b,r,rfl,rfl,rfl,rfl,rfl,rfl,rfl,by unfold advantage;omega⟩

theorem build (i j m n o d f k : Nat) (a : k≤envelope i j m o d f) :
    possibleScore i j m n o d f k := by
  unfold envelope at a
  by_cases e : k≤min (o+f) (m+i)
  · apply arm <;> omega
  apply swap
  apply arm <;> omega

theorem exactInterval (i j m n o d f : Nat) (z : Int) :
    possibleScore i j m n o d f z ↔
      -(envelope i j m d o f : Int)≤z ∧ z≤envelope i j m o d f := by
  constructor
  · rintro ⟨t,l,a,p,w,b,q,r,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl⟩
    have x := outerBound t l a p w b q r
    have y := outerBound t l a p w q b r
    unfold advantage at *
    omega
  rintro ⟨h,e⟩
  by_cases x : 0≤z
  · have := build i j m n o d f z.toNat (by omega)
    rwa [Int.toNat_of_nonneg x] at this
  have := negate _ _ _ _ _ _ _ _ (build i j m n d o f (-z).toNat (by omega))
  rwa [show -(((-z).toNat : Nat) : Int)=z by omega] at this

#print axioms exactInterval
end Alignment
end CutModel
