import ProfileSix
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Rect
open Linear
variable {Y : Type} {vs ws : List (Mask Y)} {bs : List (Mask X × Mask Y)}

namespace Six

def pairs : List (S × S) := [(0,0),(0,1),(1,1),(2,2),(2,3),(3,3),(4,4),(4,5),(5,5)]
def probes := pairs.map fun p => (exceptAt p.1,exceptAt p.2)
def bits (i j : S) := pairs.map fun p => (i != p.1 && j != p.2)

set_option maxHeartbeats 2000000 in
theorem distinguish :
    ∀ i j k l : S, bits i j=bits k l → i=k ∧ j=l := by decide +kernel

theorem nine : fits tests tests probes ∧ reads tests tests probes ∧ probes.length=9 := by
  refine ⟨?_,?_,rfl⟩
  · intro p m
    obtain ⟨u,_,rfl⟩ := List.mem_map.mp m
    exact ⟨valid _,valid _⟩
  rintro ⟨i,j⟩ ⟨k,l⟩ h
  have b : bits i j=bits k l := by
    apply List.map_congr_left
    intro u m
    have p : (exceptAt u.1,exceptAt u.2)∈probes := List.mem_map.mpr ⟨_,m,rfl⟩
    apply Bool.eq_iff_iff.mpr
    simpa only [Bool.and_eq_true,bne_iff_ne,rect,exceptAt] using h _ p
  obtain ⟨rfl,rfl⟩ := distinguish _ _ _ _ b
  exact ⟨fun _ _ => Iff.rfl,fun _ _ => Iff.rfl⟩

theorem noLeast : ¬∃ F, least tests F := by
  rintro ⟨F,h⟩
  have none (t) (a : F t) : False := by
    have g : forcedSet tests t := (leastLaw.mp h).1 ▸ a
    obtain ⟨m,x,y,f,b,e⟩ := g
    rcases List.mem_cons.mp m with rfl|p
    · exact b trivial
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp p
    have v := e (exceptAt x) (valid _) (fun z => f (inj z))
    have : y=x := Classical.byContradiction fun d => (v.mpr d) rfl
    exact b (this.symm ▸ f)
  exact (show (0:S)≠1 by decide) (unique (h.2.1 0 1 (fun _ a => False.elim (none _ a))))

#print axioms nine
#print axioms noLeast
end Six
end Rect
end Profiles
end Shared
