import RangeGraphs
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

open Copies Residual
variable {H G : Row} {I : Nat → Prop}

def Includes (H G : Row) := ∀ x c n, H x c n → G x c n

def Preserved (I : Nat → Prop) (H G : Row) :=
  ∀ x, I x → ∀ c, Live G I [x] c → H x c (dist G x c)

theorem monoRows (a : Includes H G) (t : Sum H w c n) : Sum G w c n := by
  induction w generalizing n with
  | nil => exact t
  | cons i w ih =>
    obtain ⟨_,_,u,v,rfl⟩ := t
    exact ⟨_,_,a _ _ _ u,ih v,rfl⟩

theorem necessary (a : Includes H G) (e : Pure I H G) : Preserved I H G := by
  rintro x ix c ⟨v,o,u⟩
  have p : Picks G (x::v) c := u
  have win := rawCost p
  have ov : Over I (x::v) := by
    intro i t
    rcases List.mem_cons.mp t with rfl|t
    · exact ix
    exact o i t
  obtain ⟨j,k,t,r,y⟩ := ((e _ ov p.1 c _).mpr win).1
  have b := (shortest (show Reach G x c from ⟨j,a _ _ _ t⟩)).2 j (a _ _ _ t)
  have d := lower (monoRows a r)
  change dist G x c + cost G v c=j+k at y
  rwa [show dist G x c=j by omega]

theorem reconstruct (t : ∀ x ∈ w, H x c (dist G x c)) :
    Sum H w c (cost G w c) := by
  induction w with
  | nil => rfl
  | cons x xs ih =>
    exact ⟨_,_,t x List.mem_cons_self,ih (fun i m => t i (List.mem_cons_of_mem _ m)),rfl⟩

theorem cellLaw (a : Includes H G) : Pure I H G ↔ Preserved I H G := by
  refine ⟨necessary a,fun p => ?_⟩
  have d : Dominates I H G :=
    fun _ _ _ _ _ t => ⟨_,_,monoRows a t,.inr ⟨rfl,Nat.le_refl _⟩⟩
  apply (upperWitness d).mpr
  intro v o l j m t
  have b : Picks G v j := ⟨l,m,t⟩
  rw [(unique t (rawCost b)).2]
  apply reconstruct
  intro i y
  have z := List.perm_cons_erase y
  exact p i (o i y) j ⟨v.erase i,
    fun x hx => o _ (z.symm.subset (List.mem_cons_of_mem _ hx)),(MaxKey.permPick z).mp b⟩

theorem cellInterval (a : lo ⊆ hi) :
    Uniform ids (Between lo hi) ↔ Preserved (visible ids) (expose ids lo) (expose ids hi) :=
  (interval a).trans (cellLaw (fun _ _ _ t => ⟨t.1,more a t.2⟩))

#print axioms cellLaw
#print axioms cellInterval
end Interval
end Envelope
