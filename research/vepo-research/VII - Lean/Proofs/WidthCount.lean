import SupportCount
import HistoryDiameter
namespace Envelope
namespace Width
open Winners Copies Duel
variable {xs ys ids ls rs w : Word} {T U : Table} {H G : Row} {I : Nat → Prop} {i k : Nat}
  {cs : Counts.Formula Nat}

def Few (w : Word) (k : Nat) := ∃ s : Word, w ⊆ s ∧ s.length ≤ k

theorem thin (a : Counts.Models xs ys ([enough]::cs)) :
    ∃ us : Word, us.Sublist xs ∧ us.length ≤ max 1 cs.length ∧
      ∃ zs, Counts.Models us zs ([enough]::cs) := by
  have h : Counts.Holds xs ys Exterior.Packing.total := by
    obtain ⟨p,t,g⟩ := a _ (List.mem_cons_self ..)
    obtain rfl := List.mem_singleton.mp t
    change (2:Int) ≤ Counts.dot (fun _ => 1) xs ys at g
    change (1:Int) ≤ Counts.dot (fun _ => 1) xs ys
    omega
  obtain ⟨us,b,l,zs,y,t⟩ := Exterior.Packing.sparseFormula (cs:=cs)
    (fun _ m => a _ (List.mem_cons_of_mem _ m)) h
  refine ⟨us,b,l,Counts.scale 2 zs,fun c m => ?_⟩
  rcases List.mem_cons.mp m with rfl|m
  · refine ⟨enough,by simp,?_⟩
    change (1:Int) ≤ Counts.dot (fun _ => 1) us zs at t
    change (2:Int) ≤ Counts.dot (fun _ => 1) us (Counts.scale 2 zs)
    rw [Counts.scaled]
    omega
  obtain ⟨p,r,g⟩ := y _ m
  refine ⟨p,r,?_⟩
  rw [Counts.Holds,Counts.scaled]
  unfold Counts.Holds at g
  omega

theorem retain (a : Counts.Models xs ys (problem T (ls++rs) [] i)) :
    ∃ us : Word, us.Sublist xs ∧ us.length ≤ max 1 rs.length ∧
      ∃ zs, Counts.Models us zs (problem T rs [] i) := by
  obtain ⟨l,_,g⟩ := parts.mp a
  have y : Counts.Models xs ys (problem T rs [] i) :=
    parts.mpr ⟨l,by simp,fun j m => g j (List.mem_append_right _ m)⟩
  simp only [problem,List.map_nil,List.nil_append] at y ⊢
  simpa only [List.length_map] using thin y

#print axioms thin
end Width
end Envelope
