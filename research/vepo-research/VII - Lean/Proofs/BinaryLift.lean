import BinaryPack
namespace Envelope
namespace Binary
open Copies Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word} {i j x n p q d B : Nat}

def Mixed (w : Word) := ∃ x ∈ w, ∃ y ∈ w, x ≠ y

theorem size (h : Mixed s) : 2 ≤ s.length := by
  obtain ⟨x,a,y,b,c⟩ := h
  have z : [x,y] ⊆ s := by simp [List.cons_subset,a,b]
  exact List.Nodup.length_le_of_subset (by simp [c]) z

theorem support (a : Over I w) (l : ∀ x, I x → x ∈ s) :
    w.eraseDups.length ≤ s.length :=
  (Arms.distinct w).length_le_of_subset (fun _ t => l _ (a _ (List.mem_eraseDups.mp t)))

theorem weak (h : ∀ x ∈ w, dist G x j ≤ dist H x i) :
    cost G w j ≤ cost H w i ∧
      (cost G w j = cost H w i → ∀ x ∈ w, dist G x j = dist H x i) := by
  induction w with
  | nil => simp [cost]
  | cons x w ih =>
    have f := h x (by simp)
    obtain ⟨a,b⟩ := ih (fun _ m => h _ (List.mem_cons_of_mem _ m))
    change dist G x j + cost G w j ≤ dist H x i + cost H w i ∧
      (dist G x j + cost G w j = dist H x i + cost H w i → _)
    refine ⟨by omega,fun e y m => ?_⟩
    rcases List.mem_cons.mp m with rfl|m
    · omega
    exact b (by omega) y m

theorem persist (sub : v ⊆ w) (a : ∀ x ∈ w, dist G x j ≤ dist H x i)
    (b : Before (cost G v j) j (cost H v i) i) :
    Before (cost G w j) j (cost H w i) i := by
  obtain ⟨f,g⟩ := weak a
  rcases Nat.eq_or_lt_of_le f with e|e
  · have t : cost G v j = cost H v i :=
      congrArg List.sum (List.map_congr_left (fun _ m => g e _ (sub m)))
    unfold Before at *;omega
  exact .inl e

theorem matchAt (t : Exact H G v) (a : Common H v i) :
    ∃ j, Common G v j ∧ Before (cost G v j) j (cost H v i) i := by
  obtain ⟨j,k,p⟩ := attain (realize a)
  have s := ((t j k).mp p).1
  have := lower s
  have b := p.2 _ _ (realize a)
  exact ⟨j,common s,by unfold Before at *;omega⟩

theorem liftAt (r : Sum H w i n) (a : Common G w j)
    (b : Before (cost G w j) j (cost H w i) i) :
    ∃ j m, Sum G w j m ∧ Before m j n i := by
  have := lower r
  exact ⟨j,_,realize a,by unfold Before at *;omega⟩

theorem mixedImprove (o : Over I w) (l : Mixed w) (b : w.eraseDups.length ≤ d)
    (h : ∀ i, Common H w i → ∀ x ∈ w, 1 ≤ dist H x i ∧ dist H x i ≤ 2)
    (g : ∀ j, Common G w j → ∀ x ∈ w, 1 ≤ dist G x j ∧ dist G x j ≤ 2)
    (t : ExactTo I H G (limit d)) : Improves H G w := by
  intro i n r
  have sh := h i (common r)
  obtain ⟨v,u,z,a,b',f⟩ := pack (H:=H) (i:=i)
    (fun _ m => (sh _ (List.mem_eraseDups.mp m)).2) b
  have vw : v ⊆ w := fun _ m => List.mem_eraseDups.mp (z m)
  have wv : w ⊆ v := fun _ m => u (List.mem_eraseDups.mpr m)
  have ml : Mixed w.eraseDups := by simpa [Mixed] using l
  obtain ⟨j,c,e⟩ := matchAt (t v (fun _ m => o _ (vw m)) (Nat.le_trans (size ml) a) b')
    (i:=i) (fun _ m => common r _ (vw m))
  have cj : Common G w j := fun _ m => c _ (wv m)
  have sg := g j cj
  apply liftAt r cj
  refine persist vw ?_ e
  intro x m
  have := sh x m
  have y := sg x m
  apply Nat.le_of_not_gt
  intro no
  have := f x (List.mem_eraseDups.mpr m) (by omega)
  have := penaltyAt (G:=G) (j:=j) (x:=x) (v:=v) (fun _ z => (sg _ (vw z)).1) (by omega)
  unfold Before at e;omega

theorem monoImprove (h : UnitRows I H) (g : UnitRows I G)
    (o : Over I w) (l : 2 ≤ w.length) (a : ¬Mixed w) : Improves H G w := by
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro z;subst w;simp at l)
  have eq := List.eq_replicate_of_mem (a:=x) (l:=w)
    (fun _ e => Classical.byContradiction fun ne => a ⟨_,e,x,m,ne⟩)
  intro i n r
  have z := repeated g (o x m) w.length
  refine ⟨x,0,eq.symm ▸ z,?_⟩
  by_cases e : x=i
  · unfold Before;omega
  rw [eq] at r
  have := penalty h e _ r
  left;omega

#print axioms mixedImprove

end Binary
end Envelope
