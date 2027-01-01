import AddIncrease
namespace Envelope
namespace HistorySolver
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryAdd

def maps (z : X) (xs : List X) : Word → List (Nat → X)
  | [] => [fun _ => z]
  | i::w => xs.flatMap fun x => (maps z xs w).map fun f j => if j=i then x else f j

variable {z : X} {xs : List X} {f : Nat → X}

theorem insideMap (p : f∈maps z xs w) : ∀ i∈w, f i∈xs := by
  induction w generalizing f with
  | nil => simp
  | cons x w ih =>
    obtain ⟨y,a,r⟩ := List.mem_flatMap.mp p
    obtain ⟨g,b,rfl⟩ := List.mem_map.mp r
    intro i h
    by_cases e : i=x
    · simp [e,a]
    simp [e,ih b i ((List.mem_cons.mp h).resolve_left e)]

theorem sampleMap (z : X) (a : ∀ i∈w, f i∈xs) :
    ∃ g∈maps z xs w, ∀ i∈w, g i=f i := by
  induction w with
  | nil => exact ⟨fun _ => z,by simp [maps],by simp⟩
  | cons x w ih =>
    obtain ⟨g,p,h⟩ := ih (fun i t => a i (by simp [t]))
    refine ⟨_,List.mem_flatMap.mpr ⟨_,a x (by simp),List.mem_map_of_mem p⟩,?_⟩
    intro i r
    by_cases e : i=x
    · simp [e]
    simp [e,h i ((List.mem_cons.mp r).resolve_left e)]

def faces (w : Word) :=
  w::(maps false [false,true] w.eraseDups).map (fun g => w.eraseDups.filter g)

theorem face : v∈faces w ↔ Face w v := by
  rw [faces,List.mem_cons,List.mem_map,Face]
  refine or_congr Iff.rfl ⟨fun ⟨f,_,e⟩ => ⟨f,e.symm⟩,?_⟩
  rintro ⟨f,rfl⟩
  obtain ⟨g,p,e⟩ := sampleMap false (w:=w.eraseDups) (xs:=[false,true])
    (f:=f) (by intro i _;cases f i <;> simp)
  exact ⟨g,p,List.filter_congr e⟩

#print axioms insideMap
#print axioms sampleMap
#print axioms face
end HistorySolver
end Envelope
