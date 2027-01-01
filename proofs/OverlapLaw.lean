import OverlapCompare
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}
namespace Overlap
variable {u v : Bool}

theorem stable (p : Marks vis (arc u) x c n) : Marks vis (arc v) x c n := by
  obtain ⟨⟨w,o,⟨l,k,b⟩,m⟩,r,z⟩ := p
  have g : c=0 → x≠7 ∧ x≠8 := by
    rintro rfl
    have t := clean b
    unfold extra at t
    constructor <;> rintro rfl <;> simp [m] at t
  have s := o x m
  exact ⟨⟨w,o,⟨l,k,(pure w o l c k).mp b⟩,m⟩,
    (same (u:=u) (v:=v) ⟨s,r⟩ g).2,fun _ t => z _ (same (u:=v) ⟨s,t⟩ g).2⟩

theorem equalMarks : Marks vis (arc false)=Marks vis (arc true) := by
  funext i c n
  exact propext ⟨stable,stable⟩

theorem tie (u : Bool) : Best (graph u) [5,6] 0 4 := by
  have a : vis 5 := by simp [vis]
  have b : vis 6 := by simp [vis]
  constructor
  · refine ⟨2,2,⟨a,sound (a:=3) ?_⟩,⟨2,0,⟨b,sound (a:=3) ?_⟩,rfl,rfl⟩,rfl⟩ <;>
      cases u <;> decide
  intro d m s
  obtain ⟨i,j,⟨_,r⟩,⟨k,l,⟨_,t⟩,g,rfl⟩,rfl⟩ := s
  have p := (lookup a).mp r
  have q := (lookup b).mp t
  have z : l=0 := g
  cases u <;> simp [paths,parents,Before] at p q ⊢ <;> grind

theorem absent (u : Bool) : ¬Sum (graph u) [7,8] c n := by
  rintro ⟨i,j,⟨a,r⟩,⟨k,l,⟨b,t⟩,_,_⟩,_⟩
  have p := (lookup a).mp r
  have q := (lookup b).mp t
  cases u <;> simp [paths,parents] at p q <;> grind

def mixed := core vis (arc false) (arc true) 15 All All

theorem witness : Sum (row vis mixed) [7,8] 0 4 := by
  have a : vis 7 := by simp [vis]
  have b : vis 8 := by simp [vis]
  have r : Route (arc false) 7 0 2 := sound (a:=3) (by decide)
  have t : Route (arc true) 8 0 2 := sound (a:=3) (by decide)
  exact ⟨2,2,⟨a,subset (route (d:=15) (C:=All) r a trivial) (fun _ _ e => .inl e)⟩,
    ⟨2,0,⟨b,subset (route (d:=30) (C:=All) t b trivial) (fun _ _ e => .inr e)⟩,rfl,rfl⟩,rfl⟩

theorem conflict :
    DAG (arc false) ∧ DAG (arc true) ∧
    Marks vis (arc false)=Marks vis (arc true) ∧
    Substitutable vis (graph false) (graph true) ∧ Best (graph false) [5,6] 0 4 ∧
    ¬Substitutable vis (graph false) (row vis mixed) := by
  refine ⟨acyclic _,acyclic _,equalMarks,(full (cut (box _)) (cut (box _))
    (units _ _) (units _ _)).mpr pure,tie _,?_⟩
  intro s
  have b : Box vis mixed (4*15) := unionBox (layerBox (box _) (by decide)) (layerBox (box _) (by decide))
  have p := (full (cut (Geometry.Fixed.Jump.enlarge (box false) (show 15≤4*15 by decide))) (cut b) (units _ _) (units _ _)).mp s
  obtain ⟨c,n,h⟩ := attain witness
  have o : Over vis [7,8] := by simp [Over,vis]
  exact absent false ((p _ o (by decide) c n).mpr h).1

#print axioms conflict
end Overlap
end Linear
end Rewire
end Envelope
