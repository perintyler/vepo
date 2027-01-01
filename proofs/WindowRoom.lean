import WindowCenter
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def room (ms : Word) (q n : Nat) :=
  (min (n+1) (q-1)+2)*markers ms≤width ms q

theorem roomOfSpace (h : (n+3)*markers ms≤width ms q) : room ms q n :=
  Nat.le_trans (Nat.mul_le_mul_right _ (by omega : min (n+1) (q-1)+2≤n+3)) h

theorem roomAt (h : room ms q n) (p : j≤n+1) (b : xs∈picks j (shifts q)) :
    (j+2)*markers ms≤width ms q := by
  have t := (pickLaw.mp b).2.length_le
  rw [lengthPick b,shifts,List.length_map,List.length_range] at t
  exact Nat.le_trans (Nat.mul_le_mul_right _ (by omega : j+2≤min (n+1) (q-1)+2)) h

theorem largest (q n : Nat) :
    ∃ xs, xs∈picks (min (n+1) (q-1)) (shifts q) := by
  refine ⟨(shifts q).take (n+1),pickLaw.mpr ⟨?_,List.take_sublist ..⟩⟩
  simp [shifts]

theorem necessary (a : 0<q) (c : Counts ms q K A) (h : xs∈picks n (shifts q))
    (z : weight (fullList ms q) (ends ms q) (atShift ms q) xs=
        power (exponent (width ms q) (markers ms) K n (rate q A xs))) :
    (n+2)*markers ms≤width ms q := by
  have e := endFits (fitPick h)
  have b : pairsCorrect (cells ms q) (marked ms) A K (endsAt q xs) :=
    (incEnd a h).imp_of_mem (fun {_ _} _ v y => c.two _ _ y (e _ v))
  have f := lower (n:=2) (xs:=cells ms q) (is:=endsAt q xs) (F:=marked ms) (A:=anyCell)
  rw [truncation,alternating,alternating,alternating,secondTotal b,
    oneTotal (fun i y => c.one i (e i y)),zeroLayer,zeroTotal,sign,sign,sign,Int.neg_neg,
    ←freeCount (fitPick h),endsAt,List.length_cons,List.length_append,lengthPick h,
    List.length_singleton,cells,List.length_range,show n+1+1=n+2 by omega] at f
  rw [mass (fitPick h),power,power,Int.ofNat_inj,Nat.pow_right_inj (by decide),
    rate,endsAt,exponent,Nat.mul_comm K (points ..)] at z
  omega

theorem needed (a : 0<q) (c : Counts ms q K A)
    (e : Model ms q K n (rate q A)) : room ms q n := by
  obtain ⟨xs,h⟩ := largest q n
  exact necessary a c h (e _ (Nat.min_le_left ..) xs h).2

#print axioms needed
end Window
end Layers
end EndTrim
