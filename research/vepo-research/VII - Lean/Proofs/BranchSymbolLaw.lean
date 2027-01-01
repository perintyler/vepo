import BranchSymbolCover
namespace Envelope
namespace HistoryBranchSymbols
open HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {ws : List Word} {R : Type}

def bill (s : Pattern n) := n+(codes s).length

theorem splitLength (x : Nat) (w : Word) :
    (w.filter (fun y => y != x)).length + w.count x=w.length := by
  induction w with
  | nil => rfl
  | cons y w ih =>
    by_cases e : y=x
    · subst y
      simp;omega
    simp [e]
    omega

theorem leaves (o : LegalList n ws) (h : Neighbors s ws) :
    n ≤ (ws.flatten.filter (fun y => y != n+3)).length := by
  have p : (List.finRange n).map (fun j => j.val+2) ⊆
      ws.flatten.filter (fun y => y != n+3) := by
    intro x b
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp b
    obtain ⟨w,m,a⟩ := h j
    have z := (of_decide_eq_true (seen (o w m) a)).2
    exact List.mem_filter.mpr ⟨List.mem_flatten.mpr ⟨w,m,z⟩,by simp;omega⟩
  simpa using (distinct (List.nodup_finRange _)).length_le_of_subset p

theorem lower (o : LegalList n ws) (h : Neighbors s ws) :
    bill s ≤ ws.flatten.length := by
  rw [← splitLength (n+3)]
  exact Nat.add_le_add (leaves o h) (paid o h)

theorem traceLower {f : Pattern n → Word → R} (r : Transcript.Tree Word R Bool)
    (eq : ∀ w, Over (HistoryBranchClass.allowed n) w → ∀ t, answer s w=answer t w → f s w=f t w)
    (h : Solves f s r) : bill s ≤ (Transcript.trace (f s) r).flatten.length := by
  refine lower (h s).1 (necessary (fun t e => ?_))
  have z := Transcript.stable (f s) (f t) r fun w m => eq w ((h s).1 w m) t (e w m)
  exact (h t).2.mp (z.symm.trans ((h s).2.mpr rfl))

#print axioms splitLength
#print axioms leaves
#print axioms lower
#print axioms traceLower
end HistoryBranchSymbols
end Envelope
