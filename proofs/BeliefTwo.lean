import BeliefLaw
namespace Cache
namespace Belief
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def one : Cap Bool := ⟨1,0,fun _ => 0⟩

def guess : List (Event Bool Empty) → Bool
  | [] => false
  | (.ok x,b)::_ => if b then x else !x
  | (.error e,_)::_ => nomatch e

theorem identity (t : List (Event X E)) : t.map (Cache.encode id)=t := by
  induction t with
  | nil => rfl
  | cons e t ih =>
    obtain ⟨r,b⟩ := e
    cases r <;> simp [Cache.encode,ih]

theorem onlyOne {l : List Bool} {x y : Bool} (v : Fits one l) (a : x∈l) (b : y∈l) :
    x=y := by
  have w : l.length≤1 := v.2.1
  cases l with
  | nil => cases a
  | cons k l =>
    simp at w
    subst l
    simp at a b
    exact a.trans b.symm

theorem nextKey {r t : List (Event Bool Empty)} {x : Bool}
    (h : Plan one [] (r++t)) (v : Need x t) :
    x=guess (t.take 1) := by
  obtain ⟨l,u,z⟩ := Residence.cut (by simp [Fits]) h
  cases t with
  | nil => cases v
  | cons e t =>
    obtain ⟨a,b⟩ := e
    cases a with
    | error e => cases e
    | ok y =>
      cases b with
      | true =>
        have m := Preview.needed v z
        cases z with
        | step c _ _ _ => exact onlyOne u m c
      | false =>
        rw [Need] at v
        cases x <;> cases y <;> simp_all [guess]

theorem noError (n : Nat) : ExistsRule n 1 Empty one one id := by
  apply window.mpr
  intro q t _
  unfold atCut
  apply shrink (p:=[guess ((t.map (Cache.encode id)).take 1)]) (by simp [Fits,one]) (distinct ..)
  intro x m
  obtain ⟨r,⟨h,v,w⟩,y,z⟩ := (Belief.mem (src:=one) (fun _ a => a.2)).mp m
  rw [identity] at w
  rw [List.mem_singleton,← y]
  exact nextKey (w ▸ v.2) z

#print axioms identity
#print axioms onlyOne
#print axioms nextKey
#print axioms noError
end Belief
end Cache
