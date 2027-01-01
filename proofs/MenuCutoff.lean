import RenameKeys
namespace Occupancy
namespace BinaryMenu
open Batch
variable {k T : Nat}

def Witness (k T : Nat) (xs ys : List Word) :=
  xs.length=T ∧ ys.length=T ∧ Bounded xs k ∧ Bounded ys k ∧
    (∀ b<k, occupancy xs b=occupancy ys b) ∧ occupancy xs k≠occupancy ys k

def Restricted (k T : Nat) :=
  ∃ d, 0<d ∧ ∃ ws vs : List Word, ws.length=T ∧ vs.length=T ∧ Long ws d ∧ Long vs d ∧
    Witness k T (run ws (T+d)) (run vs (T+d))

theorem encodePair (a : Delayed k T) : Restricted k T := by
  obtain ⟨xs,ys,l,r,b,c,u,v⟩ := a
  obtain ⟨W,h⟩ : ∃ W, ∀ y∈xs++ys, y≤W := by
    generalize xs++ys=zs
    induction zs with
    | nil => exact ⟨0,by simp⟩
    | cons x zs ih =>
      obtain ⟨m,p⟩ := ih
      exact ⟨m+x,List.forall_mem_cons.mpr ⟨by omega,fun y t => by have := p y t; omega⟩⟩
  have a (x) (m : x∈xs) := h x (by simp [m])
  have d (y) (m : y∈ys) := h y (by simp [m])
  have p := aligned a 0
  have q := aligned d 0
  have s := representation a
  have t := representation d
  rw [l] at s
  rw [r] at t
  simp only [l,Nat.zero_add] at p
  simp only [r,Nat.zero_add] at q
  refine ⟨T+W+1,by omega,_,_,p.1,q.1,p.2,q.2,?_⟩
  rw [s,t]
  have e : Embeds (code T W) := inject T W
  refine ⟨by simpa using l,by simpa using r,limit e b,limit e c,?_,?_⟩
  · intro j m
    rw [transfer e,transfer e,u j m]
  · rw [transfer e,transfer e]; exact v

theorem necessary {xs ys : List Word} (h : Witness (k+2) T xs ys) :
    Collision (k+2) T := by
  obtain ⟨a,b,h,u,p,q⟩ := h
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

theorem precise (k T : Nat) : Restricted (k+2) T ↔ (k+2)*2^k≤T := by
  constructor
  · rintro ⟨_,_,_,_,_,_,_,_,w⟩
    have t := firstCollision.mp (necessary w)
    rw [← Int.ofNat_le]
    simpa [threshold] using t
  · exact fun h => encodePair ((cutoff k T).mpr h)
#print axioms precise
end BinaryMenu
end Occupancy
