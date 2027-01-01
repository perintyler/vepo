import RayNormal
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

def item : Token → Item
  | .old i => .old i
  | .pair i j d => .site ⟨i,0⟩ ⟨j,d⟩
  | .tick i => .old i

theorem recover (p : plain I xs) : ok I (xs.map item) ∧ (xs.map item).map normal=xs := by
  constructor
  · intro t m
    obtain ⟨a,b,rfl⟩ := List.mem_map.mp m
    have k := p _ b
    cases a with
    | old _ | pair _ _ _ => exact k
    | tick _ => contradiction
  rw [List.map_map]
  refine (List.map_congr_left (g:=id) ?_).trans (List.map_id _)
  intro t m
  have r := p t m
  cases t <;> simp [basic,item,normal] at *

theorem basicLaw (h : Valid H I T) (g : Valid G I U) :
    Menus.agree I H G ↔ basicTest I T U := by
  constructor
  · intro a xs p z l c
    obtain ⟨v,k⟩ := recover p
    obtain ⟨i,b⟩ := z
    have m : mixed (xs.map item) := ⟨i,List.mem_map.mpr ⟨_,b,rfl⟩⟩
    simpa only [winLaw h v,winLaw g v,normalizeAll,k,List.length_map,l,true_and]
      using a _ v m c
  intro a ts v m c
  obtain ⟨i,b⟩ := m
  rw [winLaw h v,winLaw g v,normalizeAll,normalizeAll]
  exact and_congr_right fun l =>
    a _ (plainMap v) ⟨i,List.mem_map.mpr ⟨_,b,rfl⟩⟩ (by simpa using l) c

#print axioms basicLaw
end Rays
end LiteralTest
end Envelope
