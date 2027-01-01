import RealizeRow
namespace Occupancy
namespace Batch
variable {X Y : Type} {n k b : Nat}

theorem realizeValid {f : Row} {T : Int} (a : Valid k T f) :
    ∃ xs : List Nat, Bounded xs k ∧ (xs.length:Int)=T ∧
      ∀ b, occupancy xs b=forecast k T f b := by
  obtain ⟨xs,h,l⟩ := realize a.1
  have z := sameForecast l T 1
  rw [one,one,(valid h).2,a.2] at z
  refine ⟨xs,h,z,fun b => ?_⟩
  rw [← matchesDraws h,z,sameForecast l]

def Delayed (k T : Nat) :=
  ∃ xs ys : List Nat, xs.length=T ∧ ys.length=T ∧ Bounded xs k ∧ Bounded ys k ∧
    (∀ b<k, occupancy xs b=occupancy ys b) ∧ occupancy xs k≠occupancy ys k

theorem cutoff (k T : Nat) : Delayed (k+2) T ↔ (k+2)*2^k≤T := by
  have e : threshold k≤(T:Int) ↔ (k+2)*2^k≤T := by
    rw [← Int.ofNat_le]
    simp [threshold]
  rw [← e,← firstCollision]
  constructor
  · rintro ⟨xs,ys,a,b,h,u,p,q⟩
    have r := valid h
    have s := valid u
    rw [a] at r
    rw [b] at s
    have l (j) : forecast (k+2) T (profile xs) j=occupancy xs j := by
      rw [← matchesDraws h,a]
    have m (j) : forecast (k+2) T (profile ys) j=occupancy ys j := by
      rw [← matchesDraws u,b]
    refine ⟨_,_,r,s,?_,?_⟩
    · intro j t; rw [l,m,p _ (by omega)]
    · intro y; exact q ((l _).symm.trans ((sameForecast y T _).trans (m _)))
  · rintro ⟨f,g,a,b,h,u⟩
    obtain ⟨xs,v,r,d⟩ := realizeValid a
    obtain ⟨ys,w,s,c⟩ := realizeValid b
    refine ⟨xs,ys,by omega,by omega,v,w,?_,?_⟩
    · intro j t; rw [d,c,h _ (by omega)]
    · intro eq
      apply u
      apply (recovery (T:=T)).mp
      intro i m
      by_cases z : i=k+2
      · subst i; rw [← d,← c,eq]
      exact h _ (by omega)
#print axioms cutoff
end Batch
end Occupancy
