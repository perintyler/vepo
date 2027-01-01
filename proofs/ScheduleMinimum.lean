import ScheduleSwap
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

variable {ts vs' : List (X → Bool)} {g' : Group X S} {groups : List (Group X S)}

def dominates {Y : Type} (ds : List (Block Y S)) (bs : List (Block X S)) :=
  ∀ b∈bs, ∃ c∈ds, c.1=b.1 ∧ rank b.2≤rank c.2

theorem transfer {Y : Type} {ds : List (Block Y S)} (w : free (masks bs))
    (d : dominates ds bs) : total bs≤rank (pack ds) := by
  have aux (as' : List (Block X S)) (e : dominates ds as') :
      ∃ us : List (Block Y S), (∀ b∈us, b∈ds) ∧ masks us=masks as' ∧ total as'≤total us := by
    induction as' with
    | nil => exact ⟨[],by simp,rfl,Nat.le_refl _⟩
    | cons b bs ih =>
      obtain ⟨c,l,h,q⟩ := e b List.mem_cons_self
      obtain ⟨us,p,m,v⟩ := ih (fun _ n => e _ (List.mem_cons_of_mem _ n))
      refine ⟨c::us,?_,?_,Nat.add_le_add q v⟩
      · intro g n
        rcases List.mem_cons.mp n with rfl|u
        · exact l
        exact p _ u
      change c.1::masks us=b.1::masks bs
      rw [h,m]
  obtain ⟨us,p,m,v⟩ := aux _ d
  exact Nat.le_trans v (tight (bs:=us) (by rw [m];exact w) p).1

theorem least {Y : Type} {ds : List (Block Y S)} (d : dominates ds cs) :
    total (greedy cs)≤rank (pack ds) := by
  obtain ⟨u,v,_⟩ := certifies cs
  exact transfer u (fun _ m => d _ (v _ m))

theorem sameMask (ts : List (X → Bool)) (g : Group X S) : (swap ts g).1=g.1 := rfl

theorem booleanMinimum [Nonempty X] (v : valid groups) :
    ∃ ts, (∀ t∈ts, ∃ g∈groups, t∈g.2) ∧ valid (groups.map (swap ts)) ∧
      (∀ g∈groups, (swap ts g).1=g.1 ∧ (swap ts g).2.length=g.2.length ∧ rank (localCols (swap ts g))=rank (localCols g)) ∧
      rank ((groups.map (swap ts)).flatMap outputs)=total (greedy (fields groups)) := by
  obtain ⟨ts,l,n,u⟩ := stockSupply groups
  have p := sufficient l n
  have a : valid (groups.map (swap ts)) := by
    refine ⟨by simpa using v.1,?_⟩
    intro c k
    obtain ⟨g,l,rfl⟩ := List.mem_map.mp k
    rw [← List.length_pos_iff,sameLength]
    exact List.length_pos_iff.mpr (v.2 _ l)
  refine ⟨ts,u,a,fun _ m => ⟨rfl,sameLength ts _,sameLocal p m⟩,?_⟩
  rw [rankLaw a]
  have e := (minimum (certifies (fields groups)) p).2 (suffixNested p)
  rw [← e]
  exact same (includeAll (fun _ h => (sameFields _ _ _).mpr h))
    (includeAll (fun _ h => (sameFields _ _ _).mp h))

theorem taggedMinimum {Y : Type} {other : List (Group Y S)} (p : valid other)
    (q : dominates (fields other) (fields groups)) :
    total (greedy (fields groups)) ≤ rank (other.flatMap outputs) := by
  rw [rankLaw p]
  exact least q

#print axioms least
#print axioms booleanMinimum
end Schedule
end Shared
