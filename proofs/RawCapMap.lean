import IfaceLaw
namespace Envelope
namespace HistoryRawCap
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

def Checks (k : Nat) (Q P : Policy) :=
  ∀ w, P w → ∀ f : Nat → Nat, Mixed (w.map f) → width (w.map f)≤k →
    ∃ u, Q u ∧ Matches u (w.map f)

theorem required (h : Within k Q P) : Checks k Q P := by
  intro w p f m l
  have a := sourceMixed (List.Subset.refl (w.map f)) m
  exact exactLaw.mp h _ ⟨m,l,w,⟨a,w,p,.inl rfl⟩,f,rfl⟩

def project (w : Word) (d : Nat) (i : Nat) :=
  let j := w.eraseDups.idxOf i
  if j<d then j else 0

theorem projection (a : 2≤d) (l : d≤width w) :
    Mixed (w.map (project w d)) ∧ width (w.map (project w d))=d := by
  have s : List.range d⊆w.map (project w d) := by
    intro i p
    obtain ⟨j,b,e⟩ := List.mem_map.mp (labels l p)
    exact List.mem_map.mpr ⟨j,b,by simp [project,e,List.mem_range.mp p]⟩
  obtain ⟨x,p,y,t,e⟩ := byRange a
  refine ⟨⟨x,s p,y,s t,e⟩,Nat.le_antisymm ?_ ?_⟩
  · apply overCap (I:=members (List.range d)) (capLaw.mpr (by simp [rangeWidth]))
    intro z u
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp u
    apply List.mem_range.mpr
    unfold project
    dsimp only
    split <;> omega
  have r : List.range d⊆(w.map (project w d)).eraseDups :=
    fun _ b => List.mem_eraseDups.mpr (s b)
  simpa [width] using List.nodup_range.length_le_of_subset r

theorem force (h : Checks k Q P) (p : P w) (a : 2≤d) (l : d≤width w) (t : d≤k) :
    Wide Q d := by
  obtain ⟨m,e⟩ := projection a l
  obtain ⟨u,b,g⟩ := h _ p _ m (by rwa [e])
  exact ⟨u,b,by rw [← e];exact supportLe g⟩

#print axioms required
#print axioms projection
#print axioms force
end HistoryRawCap
end Envelope
