import WitnessBox
namespace Pins
namespace Trade

structure Part where
  V : Type
  G : Graph V
  w : Nat
  n : Nat
  pos : 0 < n
  family : Family G 1 n
  tree : Tree V
  ok : Closes G 1 tree
  size : leaves tree = n

def ring (m w : Nat) (o : m%2=1) : Part :=
  ⟨Nat,cycle m,w,2*m,by omega,cycleFamily o,solve m,solveCloses o,solveSize (by omega)⟩

noncomputable def pool (p : Part) :=
  (List.finRange p.n).map (Classical.choose p.family)

theorem poolSize (p : Part) : (pool p).length = p.n := by simp [pool]

theorem poolDefect (p : Part) {x : Input p.V} (m : x ∈ pool p) : defect p.G x = 1 := by
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp m
  exact Nat.le_antisymm ((Classical.choose_spec p.family).1 i)
    (Nat.le_trans (p.ok _) (valid (x:=_) rfl))

theorem unitBound (p : Part) (R : Input p.V → Prop)
    (h : 0 < count R (pool p)) : credit p.G R ≤ 1 := by
  obtain ⟨x,m,u⟩ := counted.mp h
  exact Nat.le_trans (valid u) (Nat.le_of_eq (poolDefect p m))

theorem exclusive (p : Part) (R : Input p.V → Prop) (h : 1 ≤ credit p.G R) :
    count R (pool p) ≤ 1 := by
  classical
  let f := Classical.choose p.family
  let a := (List.finRange p.n).filter (fun i => decide (R (f i)))
  have eq : count R (pool p) = a.length := by
    simp [count,pool,List.filter_map,a,f,Function.comp_def]
  rw [eq]
  by_cases ex : ∃ i, i ∈ a
  · obtain ⟨i,m⟩ := ex
    have sub : a ⊆ [i] := by
      intro j u
      have inR (l : Fin p.n) (v : l ∈ a) : R (f l) := by simpa [a] using v
      exact List.mem_singleton.mpr ((Classical.choose_spec p.family).2 j i
        (Nat.le_trans h (share (inR j u) (inR i m))))
    exact ((List.nodup_finRange _).sublist List.filter_sublist).length_le_of_subset sub
  · cases e : a with
    | nil => simp
    | cons x xs => exact False.elim (ex ⟨x,by simp [e]⟩)

def copies {V : Type} (G : Graph V) : Nat → Graph V
  | 0 => []
  | w+1 => G ++ copies G w

theorem repeatCount {V : Type} (G : Graph V) (P : V × V → Prop) (w : Nat) :
    count P (copies G w) = w * count P G := by
  induction w with
  | zero => simp [copies,count]
  | succ w ih => rw [copies,unite,ih,Nat.succ_mul,Nat.add_comm]

theorem repeatCredit (p : Part) (R : Input p.V → Prop) :
    credit (copies p.G p.w) R = p.w * credit p.G R := repeatCount _ _ _

#print axioms exclusive
#print axioms poolDefect
end Trade
end Pins
