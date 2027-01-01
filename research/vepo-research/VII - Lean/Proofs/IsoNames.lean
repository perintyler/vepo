import WideGap
namespace Envelope
namespace HistoryIso
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

variable {f g : Nat → Nat}

def Profile (u v : Word) := ∃ f, Named u f ∧ Ratio (u.map f) v

def Uniform (w : Word) := Ratio w.eraseDups w

theorem back (a : u.Nodup) (t : u⊆v) (l : v.length≤u.length) : v⊆u := by
  intro i p
  apply Classical.byContradiction
  intro z
  have r := (List.nodup_cons.mpr ⟨z,a⟩).length_le_of_subset (l₂:=v)
    (by intro x q;rcases List.mem_cons.mp q with rfl|h;exact p;exact t h)
  rw [List.length_cons] at r
  omega

theorem injective (e : width u=width v) (s : v⊆u.map f) : Named u f := by
  obtain ⟨g,q⟩ := HistoryAtom.choose s
  have p : Named v.eraseDups g := by
    intro i a j b h
    rw [← (q i (List.mem_eraseDups.mp a)).2,← (q j (List.mem_eraseDups.mp b)).2,h]
  have t : v.eraseDups.map g⊆u.eraseDups := by
    intro i m
    obtain ⟨j,l,rfl⟩ := List.mem_map.mp m
    exact List.mem_eraseDups.mpr (q _ (List.mem_eraseDups.mp l)).1
  have r := back (namedMap p (Arms.distinct _)) t
    (by rw [List.length_map];exact Nat.le_of_eq e)
  have h : ∀ x∈u, g (f x)=x := by
    intro x b
    obtain ⟨i,a,rfl⟩ := List.mem_map.mp (r (List.mem_eraseDups.mpr b))
    rw [(q i (List.mem_eraseDups.mp a)).2]
  exact fun i a j b k => (h i a).symm.trans ((congrArg g k).trans (h j b))

theorem reverse (p : Mixed u) (a : Mixed v) (r : Profile u v) : Profile v u := by
  obtain ⟨f,m,z⟩ := r
  obtain ⟨g,q⟩ := HistoryAtom.choose (onto p z)
  refine ⟨g,fun i a j b h => ?_,?_⟩
  · rw [← (q i a).2,← (q j b).2,h]
  have l := push (u:=v) (v:=u.map f) (fun i => (z i).symm) g
  have t : (u.map f).map g=u := by
    rw [List.map_map]
    have d : ∀ i∈u, (g ∘ f) i=id i := by
      intro i b
      have x := HistoryCover.support z (positive a) (List.mem_map_of_mem b)
      exact m _ (q _ x).1 _ b (q _ x).2
    rw [List.map_congr_left d,List.map_id]
  rwa [t] at l

#print axioms back
#print axioms injective
#print axioms reverse
end HistoryIso
end Envelope
