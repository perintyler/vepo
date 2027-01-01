import AtomClass
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

theorem choose (t : v⊆w.map f) :
    ∃ g : Nat → Nat, ∀ x∈v, g x∈w ∧ f (g x)=x := by
  classical
  have e : ∀ x, ∃ y, x∈v → y∈w ∧ f y=x := by
    intro x
    by_cases a : x∈v
    · obtain ⟨y,b,c⟩ := List.mem_map.mp (t a)
      exact ⟨y,fun _ => ⟨b,c⟩⟩
    exact ⟨0,fun p => (a p).elim⟩
  exact ⟨fun x => (e x).choose,fun x => (e x).choose_spec⟩

theorem select (t : v⊆w.map f) (d : v.Nodup) :
    ∃ r, Face w r ∧ (r.map f).Perm v := by
  obtain ⟨g,b⟩ := choose t
  let p := fun y => decide (y∈v.map g)
  let r := w.eraseDups.filter p
  have m : ∀ y, y∈r ↔ ∃ x∈v, g x=y := by
    intro y
    simp only [r,p,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq,List.mem_map]
    exact ⟨And.right,fun ⟨x,z,e⟩ => ⟨e ▸ (b x z).1,x,z,e⟩⟩
  have n : Named r f := by
    intro x a y h e
    obtain ⟨i,u,rfl⟩ := (m x).mp a
    obtain ⟨j,z,rfl⟩ := (m y).mp h
    rw [(b _ u).2,(b _ z).2] at e
    exact congrArg g e
  have l : r.Nodup := List.filter_sublist.nodup (Arms.distinct _)
  refine ⟨r,.inr ⟨p,rfl⟩,(List.perm_ext_iff_of_nodup (namedMap n l) d).mpr ?_⟩
  intro x
  rw [List.mem_map]
  constructor
  · rintro ⟨y,u,rfl⟩
    obtain ⟨j,z,rfl⟩ := (m y).mp u
    rwa [(b _ z).2]
  intro a
  exact ⟨g x,(m _).mpr ⟨x,a,rfl⟩,(b _ a).2⟩

theorem sourceMixed (t : v⊆w.map f) (a : Mixed v) : Mixed w := by
  obtain ⟨x,u,y,b,z⟩ := a
  obtain ⟨i,r,rfl⟩ := List.mem_map.mp (t u)
  obtain ⟨j,s,rfl⟩ := List.mem_map.mp (t b)
  exact ⟨i,r,j,s,fun e => z (congrArg _ e)⟩

#print axioms select
#print axioms sourceMixed
end HistoryAtom
end Envelope
