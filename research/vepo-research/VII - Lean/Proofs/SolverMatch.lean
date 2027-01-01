import SolverMaps
namespace Envelope
namespace HistorySolver
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryAdd

def images (w ids : Word) :=
  (maps 0 ids w.eraseDups).map fun f => w.map f

theorem image : v∈images u w ↔ (∃ f, u.map f=v) ∧ v⊆w := by
  rw [images,List.mem_map]
  constructor
  · rintro ⟨f,p,rfl⟩
    refine ⟨⟨f,rfl⟩,?_⟩
    intro i b
    obtain ⟨x,t,rfl⟩ := List.mem_map.mp b
    exact insideMap p _ (List.mem_eraseDups.mpr t)
  rintro ⟨⟨f,rfl⟩,h⟩
  obtain ⟨g,p,t⟩ := sampleMap 0 (w:=u.eraseDups) (xs:=w) (f:=f)
    (fun _ r => h (List.mem_map_of_mem (List.mem_eraseDups.mp r)))
  exact ⟨g,p,List.map_congr_left fun i b => t i (List.mem_eraseDups.mpr b)⟩

def mixed (w : Word) := decide (2≤width w)
theorem mixedEq : mixed w=true ↔ Mixed w := by
  unfold mixed
  rw [decide_eq_true_eq]
  exact mixedLaw

def ratio (u v : Word) :=
  (FixedProbe.many u v.length).isPerm (FixedProbe.many v u.length)

def supplies (u v : Word) := (faces u).any fun w =>
  mixed w && (images w v.eraseDups).any fun t => ratio t v

theorem suppliesLaw (m : Mixed v) : supplies u v=true ↔ Matches u v := by
  simp only [supplies,List.any_eq_true,Bool.and_eq_true,face,mixedEq,image,ratio,
    List.isPerm_iff,← HistoryCover.cross]
  constructor
  · rintro ⟨w,p,a,t,⟨⟨f,rfl⟩,_⟩,r⟩
    exact ⟨w,p,a,f,r⟩
  rintro ⟨w,p,a,f,r⟩
  exact ⟨w,p,a,_,⟨⟨f,rfl⟩,fun _ t =>
    List.mem_eraseDups.mpr (HistoryCover.support r (positive m) t)⟩,r⟩

#print axioms image
#print axioms mixedEq
#print axioms suppliesLaw
end HistorySolver
end Envelope
