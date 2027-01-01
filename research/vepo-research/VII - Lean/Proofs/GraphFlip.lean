import GraphZones
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def flip (q : Nat) (xs : List Nat) := xs.reverse.map (q-·)

theorem back (h : xs∈picks n (shifts q)) : flip q (flip q xs)=xs := by
  have u := (interior.mp h).2.2
  rw [flip,flip,←List.map_reverse,List.reverse_reverse,List.map_map]
  conv => rhs;rw [← List.map_id (l:=xs)]
  apply List.map_inj_left.mpr
  intro i y
  have := u i y
  simp only [Function.comp_apply,id_eq]
  omega

theorem flipPick (h : xs∈picks n (shifts q)) : flip q xs∈picks n (shifts q) := by
  obtain ⟨t,u,v⟩ := interior.mp h
  rw [interior,flip]
  refine ⟨by simp [t],?_,?_⟩
  · rw [Inc,List.pairwise_map,List.pairwise_reverse]
    exact u.imp_of_mem (fun i j y => by have := v _ i;have := v _ j;omega)
  intro i y
  obtain ⟨j,p,rfl⟩ := List.mem_map.mp y
  have := v j (List.mem_reverse.mp p)
  omega

theorem flipGood (h : xs∈picks n (shifts (stop m g))) (a : admissible m g G xs) :
    admissible m g G (flip (stop m g) xs) := by
  have v := (interior.mp h).2.2
  refine ⟨?_,?_⟩
  · intro x y
    obtain ⟨j,p,rfl⟩ := List.mem_map.mp y
    have s := List.mem_reverse.mp p
    have := v j s
    exact ⟨(a.1 j s).2,by rw [show stop m g-(stop m g-j)=j by omega];exact (a.1 j s).1⟩
  rw [flip,List.pairwise_map,List.pairwise_reverse]
  apply a.2.imp_of_mem
  intro i j u w e
  have := v i u
  have := v j w
  rwa [show stop m g-i-(stop m g-j)=j-i by omega]

#print axioms flipGood
end Graph
end Layers
end EndTrim
