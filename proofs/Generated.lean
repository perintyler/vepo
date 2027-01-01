import OrbitLaw
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

open Classical

inductive Built (gs : Mask (I → I)) : (I → I) → Prop where
  | empty : Built gs id
  | step {f r} : Built gs f → gs r → Built gs (f ∘ r)

variable {gs hs : Mask (I → I)} {ps qs : List (I → I)} {s : Frame I}

theorem together {p r} (u : Built gs p) (v : Built gs r) : Built gs (p ∘ r) := by
  induction v with
  | empty => exact u
  | @step f r _ m ih => exact Built.step (f:=p ∘ f) (r:=r) ih m

theorem movesAll (g : ∀ r, gs r → rearranges s r)
    {p} (h : Built gs p) : rearranges s p := by
  induction h with
  | empty => simp [rearranges]
  | @step p r _ m ih =>
    unfold rearranges
    rw [← List.map_map]
    exact ((g r m).map p).trans ih

theorem covered (s : Frame I) (js : List I) :
    ∃ fs : List (I → I), ∀ f : I → I, ∃ g∈fs, ∀ i∈js, g i=f i := by
  induction js with
  | nil => exact ⟨[id],fun _ => ⟨id,by simp,by simp⟩⟩
  | cons j js ih =>
    obtain ⟨fs,m⟩ := ih
    refine ⟨fs.flatMap (fun g => s.sites.map (setAt g j)),fun f => ?_⟩
    obtain ⟨g,n,q⟩ := m f
    refine ⟨setAt g j (f j),List.mem_flatMap.mpr
      ⟨g,n,List.mem_map.mpr ⟨f j,s.covers _,rfl⟩⟩,?_⟩
    intro i t
    by_cases e : i=j
    · simp [setAt,e]
    · simp [setAt,e,q i (by simpa [e] using t)]

theorem uniqueList (xs : List X) : ∃ ys : List X, ys.Nodup ∧ ∀ x, x∈ys ↔ x∈xs := by
  induction xs with
  | nil => exact ⟨[],by simp⟩
  | cons x xs ih =>
    obtain ⟨ys,d,t⟩ := ih
    by_cases h : x∈ys
    · exact ⟨ys,d,fun y => by rw [List.mem_cons,← t]; grind⟩
    · exact ⟨x::ys,List.nodup_cons.mpr ⟨h,d⟩,by simp [t]⟩

def Lists (gs : Mask (I → I)) (ps : List (I → I)) := ∀ p, p∈ps ↔ Built gs p

theorem enumerate (g : ∀ r, gs r → rearranges s r) :
    ∃ ps, Closed s ps ∧ Lists gs ps := by
  obtain ⟨fs,c⟩ := covered s s.sites
  have all (f : I → I) : f∈fs := by
    obtain ⟨r,h,e⟩ := c f
    have eq : r=f := funext (fun i => e i (s.covers i))
    exact eq ▸ h
  obtain ⟨ps,d,v⟩ := uniqueList (fs.filter (fun r => decide (Built gs r)))
  have l : Lists gs ps := fun p => by simp [v,all]
  refine ⟨ps,⟨?_,d,fun p m => movesAll g ((l p).mp m),?_⟩,l⟩
  · have := (l id).mpr .empty
    rintro rfl; contradiction
  · intro p m r n
    exact (l _).mpr (together ((l _).mp m) ((l _).mp n))

#print axioms enumerate
end Orbit
end Menus

