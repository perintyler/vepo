import SolverMatch
namespace Envelope
namespace HistorySolver
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryAdd

def project (k : Nat) (S : List Word) : List Word :=
  (S.flatMap fun w => (faces w).flatMap fun u =>
    images u (List.range (min k (width u)))).filter mixed

theorem member (p : v∈project k S) : Targets k (listed S) v := by
  obtain ⟨t,r⟩ := List.mem_filter.mp p
  have m := mixedEq.mp r
  obtain ⟨w,q,z⟩ := List.mem_flatMap.mp t
  obtain ⟨u,a,y⟩ := List.mem_flatMap.mp z
  obtain ⟨⟨f,rfl⟩,b⟩ := image.mp y
  refine ⟨m,?_,u,⟨sourceMixed (List.Subset.refl _) m,w,q,face.mp a⟩,f,rfl⟩
  exact overCap (I:=members _) (HistoryInterface.capLaw.mpr (by rw [rangeWidth];omega))
    (fun _ h => b h)

def code (w : Word) := w.map (fun i => w.eraseDups.idxOf i)

theorem backCode (w : Word) : (code w).map (decode w.eraseDups)=w := by
  rw [code,List.map_map]
  calc
    _ = w.map id := List.map_congr_left fun i p => by
      have a := List.idxOf_lt_length_iff.mpr (List.mem_eraseDups.mpr p)
      simp [decode,List.getElem?_eq_getElem a,List.getElem_idxOf]
    _ = _ := List.map_id w

theorem codeInList (p : Targets k (listed S) v) :
    code v∈project k S ∧ Matches (code v) v := by
  have m := p.1
  have a : Mixed (code v) :=
    sourceMixed (f:=decode v.eraseDups) (by rw [backCode];exact List.Subset.refl _) m
  refine ⟨List.mem_filter.mpr ⟨?_,mixedEq.mpr a⟩,_,.inl rfl,a,decode v.eraseDups,
    by rw [backCode];intro;rfl⟩
  obtain ⟨_,l,u,⟨b,w,q,r⟩,f,rfl⟩ := p
  have h : Matches u (u.map f) := ⟨u,.inl rfl,b,f,fun _ => rfl⟩
  refine List.mem_flatMap.mpr ⟨w,q,List.mem_flatMap.mpr ⟨u,face.mpr r,image.mpr
    ⟨⟨_,List.map_map.symm⟩,?_⟩⟩⟩
  intro i t
  obtain ⟨x,c,rfl⟩ := List.mem_map.mp t
  have g : (u.map f).eraseDups.idxOf x<width (u.map f) :=
    List.idxOf_lt_length_iff.mpr (List.mem_eraseDups.mpr c)
  exact List.mem_range.mpr (Nat.lt_of_lt_of_le g (Nat.le_min.mpr ⟨l,supportLe h⟩))

theorem same (k : Nat) (S : List Word) :
    Equivalent (listed (project k S)) (Targets k (listed S)) :=
  ⟨unitLaw.mpr (rawLaw.mpr fun _ p _ => ⟨_,codeInList p⟩),includeAll fun _ => member⟩

#print axioms member
#print axioms backCode
#print axioms codeInList
#print axioms same
end HistorySolver
end Envelope
