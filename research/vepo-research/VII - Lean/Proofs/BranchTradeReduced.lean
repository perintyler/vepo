import BranchTradeFrontier
namespace Envelope
namespace HistoryBranchTrade
open HistoryBranchSymbols HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {m b : Nat}

def red (s : Pattern n) := (side s true).map pairWord ++ queries s false

theorem pairScan (j : Fin n) : extract n (pairWord j)=point j := by
  funext i
  simp [extract,pairWord,point,Fin.ext_iff,show i.val≠n+1 by omega]

theorem entries (s : Pattern n) (i : Fin n) :
    extract n (scan (side s false) 1) i=true ↔ s i=false := by
  simp [extract,contains,side]
  grind

theorem redIdentifies (s : Pattern n) : Identifies HistoryBranchAdaptive.answers s (red s) := by
  intro t e
  funext i
  cases p : s i
  · let w := scan (side s false) 1
    have m : w∈red s := by
      have a : i∈side s false := by simp [side,p]
      exact List.mem_append_right _ (by simp [queries,depth,w,List.ne_nil_of_mem a])
    have h := (HistoryBranchClass.law s t (permitted (side s false) 1)).mp (e w m)
    have q := (zeros s _).mpr (fun j => (entries s j).mp)
    rw [h] at q
    exact (zeros _ _).mp q i ((entries s i).mpr p)
  have m : pairWord i∈red s :=
    List.mem_append_left _ (List.mem_map.mpr ⟨i,by simp [side,p],rfl⟩)
  have h := (HistoryBranchClass.law s t (allowedPair i)).mp (e _ m)
  rw [pairScan] at h
  have z := (zeros s (point i)).symm.trans ((show clean s (point i)=true ↔
    clean t (point i)=true by rw [h]).trans (zeros t _))
  simp [point,p] at z
  exact z

theorem redCost (s : Pattern n) : (red s).length=(codes s).length ∧
    (red s).flatten.length=bill s := by
  have v (l : List (Fin n)) : (l.map pairWord).flatten.length=2*l.length := by
    induction l with
    | nil => rfl
    | cons i l ih =>
      rw [List.map_cons,List.flatten_cons,List.length_append,ih]
      simp [pairWord];omega
  have z : (queries s false).length=steps s false := by
    simp only [queries,steps];split <;> rfl
  simp only [red,List.length_append,List.length_map,z,number,List.flatten_append,v,lengths,bill]
  have := sides s
  simp
  omega

#print axioms pairScan
#print axioms entries
#print axioms redIdentifies
#print axioms redCost
end HistoryBranchTrade
end Envelope
