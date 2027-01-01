import UnarySlope
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

open Alternating

def block (d : Nat → Int) (i : Nat) : Site :=
  ⟨i,runA (-d i).toNat,runA (d i).toNat⟩

def start (u : Int) : Site := ⟨0,runA u.toNat,runA u.toNat⟩

def floorLen (d : Nat → Int) (vs : List Nat) := (vs.map fun i => (-d i).toNat).sum

theorem blocks (d : Nat → Int) (us : List Nat) (x : Bits) :
    ∃ n, render (us.map (block d)) x=runA n ∧
      (n : Int)=floorLen d us+lin d us x := by
  induction us with
  | nil => exact ⟨0,rfl,rfl⟩
  | cons i is ih =>
    obtain ⟨n,h,e⟩ := ih
    rw [List.map_cons,renderStep,h]
    have z : (block d i).word (x (block d i).i)=
        runA (if x i then (d i).toNat else (-d i).toNat) := by
      have aux (b : Bool) : (block d i).word b=
          runA (if b then (d i).toNat else (-d i).toNat) := by cases b <;> rfl
      exact aux (x i)
    rw [z,togetherA]
    refine ⟨_,rfl,?_⟩
    simp only [lin,floorLen,List.map_cons,List.sum_cons] at e ⊢
    split <;> omega

theorem make (d : Nat → Int) (us : List Nat) (u : Int)
    (e : ∀ x, mag (u+lin d us x)=k+f x) : One f k := by
  let ss := start u::us.map (block d)
  let t := (-u).toNat+floorLen d us
  have h (x : Bits) : ∃ n, render ss x=runA n ∧ (n : Int)-t=u+lin d us x := by
    obtain ⟨n,r,p⟩ := blocks d us x
    have z : (start u).word (x (start u).i)=runA u.toNat := by cases x (start u).i <;> rfl
    unfold ss
    rw [renderStep,z,r,togetherA]
    exact ⟨_,rfl,by unfold t;omega⟩
  have g (x : Bits) : render ss x=List.replicate (render ss x).length a := by
    obtain ⟨n,r,_⟩ := h x
    simp [r,runA]
  refine ⟨a,t,ss,g,?_⟩
  intro x
  obtain ⟨n,r,p⟩ := h x
  rw [oneCost _ (g _),r,runA,List.length_replicate,p,e]

theorem unaryLaw (s : Supported vs f) : One f k ↔ Absolute vs f k := by
  refine ⟨forward s,?_⟩
  rintro ⟨g,h,p,e⟩
  exact make (weight g) vs.eraseDups (g base)
    (fun x => (congrArg mag (recover h p x)).trans (e x))

#print axioms unaryLaw
end Unary
end Residual
end Alignment
end CutModel
