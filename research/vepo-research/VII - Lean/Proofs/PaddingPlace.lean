import AliasLaw
namespace Envelope
namespace HistoryPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat}

theorem place (p : u.Nodup) (l : u.length=v.length) : ∃ F : Nat → Nat, u.map F=v := by
  refine ⟨fun i => decode v (u.idxOf i),?_⟩
  apply List.ext_getElem (by simpa)
  intro i a b
  rw [List.getElem_map,p.idxOf_getElem i (by simpa using a),decode,List.getElem?_eq_getElem b]
  rfl

theorem subsetMap (p : u.Nodup) (l : u.length≤width w) :
    ∃ f : Nat → Nat, Named u f ∧ u.map f ⊆ w := by
  let v := w.eraseDups.take u.length
  have a : u.length=v.length := by simp [v,Nat.min_eq_left (show u.length≤w.eraseDups.length from l)]
  have b : v.Nodup := (List.take_sublist ..).nodup (Arms.distinct _)
  obtain ⟨f,e⟩ := place p a
  refine ⟨f,HistoryIso.injective (v:=v) ?_ (by rw [e];exact List.Subset.refl _),?_⟩
  · rwa [nodupWidth p,nodupWidth b]
  rw [e]
  exact fun _ t => List.mem_eraseDups.mp (List.take_subset _ _ t)

theorem split (l : width u≤d+width w) :
    ∃ A C : Word, u.eraseDups=A++C ∧ A.length=min d (width u) ∧
      ∃ f, Named C f ∧ C.map f ⊆ w := by
  refine ⟨u.eraseDups.take d,u.eraseDups.drop d,(List.take_append_drop ..).symm,
    List.length_take,subsetMap ((List.drop_sublist ..).nodup (Arms.distinct _)) ?_⟩
  rw [List.length_drop]
  unfold width at *
  omega

#print axioms place
#print axioms subsetMap
#print axioms split
end HistoryPadding
end Envelope
