import RewireCommon
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

theorem finiteTrack (a : Box I E B) (b : Box I F B) :
    (∃ K, Track I K (fun _ => True) E F) ↔ Marks I E=Marks I F := by
  constructor
  · rintro ⟨_,t⟩
    exact sameMarks (forget t)
  intro h
  obtain ⟨L,p,q⟩ := commonBook a b h
  exact ⟨pool B L,.join (toSpine p (fun _ _ => trivial)) (reverse (toSpine q (fun _ _ => trivial)))⟩

theorem connected (a : Box I E B) (b : Box I F B) :
    Chain I E F ↔ Marks I E=Marks I F := by
  refine ⟨sameMarks,fun h => ?_⟩
  obtain ⟨_,t⟩ := (finiteTrack a b).mpr h
  exact forget t

theorem acyclicTrack (a : Box I E B) (b : Box I F B) (u : DAG E) (v : DAG F) :
    (∃ K, Track I K DAG E F) ↔ Marks I E=Marks I F := by
  constructor
  · rintro ⟨_,t⟩
    exact sameMarks (forget t)
  intro h
  obtain ⟨L,p,q⟩ := commonBook a b h
  exact ⟨pool B L,.join (toSpine p (fun _ s => safe p s u))
    (reverse (toSpine q (fun _ s => safe q s v)))⟩

theorem observer (a : Box I E B) (b : Box I F B) (s : Marks I E=Marks I F) :
    Substitutable I (row I E) (row I F) :=
  (full (cut a) (cut b) (units _ _) (units _ _)).mpr (chainPure ((connected a b).mpr s))

#print axioms finiteTrack
#print axioms connected
#print axioms acyclicTrack
#print axioms observer
end Rewire
end Envelope
