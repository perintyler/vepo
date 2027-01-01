import PanelFork
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

def family (n : Nat) : List Edges := []::(List.range' 2 n).map fork

theorem hits (u : Copies.Common (expose [0,1] (fork c)) [0,1] y) : y=c := by
  by_cases p : 0=y
  · obtain ⟨_,_,v⟩ := u 1 (by simp)
    cases v with
    | start => contradiction
    | step _ t => simp [fork] at t;grind
  obtain ⟨_,_,v⟩ := u 0 (by simp)
  cases v with
  | start => contradiction
  | step _ t => simp [fork] at t;grind

theorem unlike : ¬Interval.Equivalent [0,1] (fork c) [] := by
  have p : Picks (expose [0,1] (fork c)) [0,1] c := by
    apply (Copies.pick (by decide)).mpr
    constructor
    · intro y m
      exact ⟨1,m,.step .start (by simp [fork];simp at m;grind)⟩
    intro i u
    rw [hits u]
    exact .inr ⟨rfl,Nat.le_refl _⟩
  intro e
  have t := (e [0,1] (fun _ m => m) p.1 c _).mp (Residual.rawCost p)
  obtain ⟨_,_,v⟩ := Copies.common t.1 0 (by simp)
  obtain ⟨_,_,u⟩ := Copies.common t.1 1 (by simp)
  cases v <;> cases u <;> contradiction

theorem lower {ts : List Test} (v : ∀ r∈ts, Admissible [0,1] r)
    (d : ∀ es∈family n, ∀ gs∈family n, key ts es=key ts gs →
      Interval.Equivalent [0,1] es gs) : n≤ts.length := by
  have t : List.range' 2 n ⊆ ts.map Test.label := by
    intro c m
    apply Classical.byContradiction
    intro a
    apply unlike (c:=c)
    apply d _ (List.mem_cons_of_mem _ (List.mem_map.mpr ⟨c,m,rfl⟩)) _ List.mem_cons_self
    exact List.map_congr_left fun r i =>
      cannot (fun e => a (List.mem_map.mpr ⟨r,i,e⟩)) (v _ i)
  simpa using (List.nodup_range' 1).length_le_of_subset t

theorem tight : (select [0,1] (family n)).length=n := by
  apply Nat.le_antisymm
  · have t := count (ids:=[0,1]) (pop:=family n)
      (key (select [0,1] (family n))) ((family n).map (key (select [0,1] (family n))))
      (fun a m => List.mem_map.mpr ⟨a,m,rfl⟩) selected.2
    simpa [family] using t
  exact lower (fun _ t => validTest (selected.1 _ t)) selected.2

#print axioms unlike
#print axioms lower
#print axioms tight
end Panel
end Envelope
