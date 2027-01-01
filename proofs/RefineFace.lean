import RefineStep
namespace Envelope
namespace HistoryRefine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

variable {f : Nat → Nat}

theorem refineMap (a : width (w.map f)≤k) (l : k≤width w) :
    ∃ g h : Nat → Nat, width (w.map g)=k ∧ (w.map g).map h=w.map f := by
  induction a with
  | refl => exact ⟨f,id,rfl,List.map_id _⟩
  | @step n _ ih =>
    obtain ⟨g,h,e,r⟩ := ih (by omega)
    obtain ⟨p,q,t,b⟩ := step (show width (w.map g)<width w by omega)
    exact ⟨p,h ∘ q,by omega,by rw [← List.map_map,b,r]⟩

def FullAt (k : Nat) (P : Policy) (v : Word) :=
  Targets k P v ∧ width v=k

theorem direct (uP : Trial P u) (m : Mixed (u.map f))
    (a : width (u.map f)≤k) (b : k≤width u) :
    ∃ v, FullAt k P v ∧ Matches v (u.map f) := by
  obtain ⟨g,h,e,r⟩ := refineMap a b
  have c := sourceMixed (f:=h) (List.Perm.subset (List.Perm.of_eq r.symm)) m
  exact ⟨_,⟨⟨c,Nat.le_of_eq e,_,uP,g,rfl⟩,e⟩,_,.inl rfl,c,h,by rw [r];intro; rfl⟩

theorem filled (p : P w) (l : k≤width w) (t : 2≤k) :
    ∃ v, FullAt k P v := by
  obtain ⟨u,a,e⟩ := HistoryAtom.select (labels l) List.nodup_range
  have m := byRange t
  have b : Mixed (u.map (fun x => w.eraseDups.idxOf x)) := by
    obtain ⟨x,j,y,h,z⟩ := m
    exact ⟨x,e.symm.subset j,y,e.symm.subset h,z⟩
  have s := sourceMixed e.symm.subset m
  have h : width (u.map (fun x => w.eraseDups.idxOf x))=k := by
    rw [nodupWidth (e.symm.nodup List.nodup_range),e.length_eq,List.length_range]
  exact ⟨_,⟨b,Nat.le_of_eq h,u,⟨s,w,p,a⟩,_,rfl⟩,h⟩

theorem fromFace (p : P w) (l : k≤width w) (s : Face w u) (m : Mixed (u.map f))
    (a : width (u.map f)≤k) :
    ∃ v, FullAt k P v ∧ Matches v (u.map f) := by
  by_cases t : k≤width u
  · exact direct ⟨sourceMixed (List.Subset.refl _) m,w,p,s⟩ m a t
  have r : u.Nodup := by
    rcases s with rfl|⟨g,rfl⟩
    · exact (t l).elim
    exact List.filter_sublist.nodup (Arms.distinct _)
  obtain ⟨v,b⟩ := filled p l (Nat.le_trans (mixedLaw.mpr m) a)
  exact ⟨v,b,generate m (positive m)
    (by rw [List.length_map,b.2,← nodupWidth r];omega) (fun _ => rfl)⟩

#print axioms refineMap
#print axioms direct
#print axioms filled
#print axioms fromFace
end HistoryRefine
end Envelope
