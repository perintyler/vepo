import GraphScore
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

noncomputable def cliques (m n : Nat) (G : Nat → Nat → Prop) :=
  hits (picks n (List.range m)) (fun xs => xs.Pairwise G)

theorem liftInj (e : lift m g xs=lift m g ys) : xs=ys :=
  (List.map_inj_right (f:=anchor m g) (fun _ _ h => anchorInj h)).mp e

theorem double (t : 0<n) :
    answer (shifts (stop m g)) (score m g G) n=2*cliques m n G := by
  let as := (picks n (List.range m)).filter fun xs => @decide (xs.Pairwise G) (Classical.propDecidable _)
  let bs := (picks n (shifts (stop m g))).filter fun xs => @decide (complete (score m g G) xs) (Classical.propDecidable _)
  have a (xs) : xs∈as ↔ clique m n G xs := by simp [as,clique]
  have b (ys) : ys∈bs ↔ full m g n G ys := by simp [bs,full,scoreLaw]
  have e : as.Nodup := List.Pairwise.filter _ (distinct List.nodup_range)
  have f : bs.Nodup := List.Pairwise.filter _ (distinct
    (increasing.imp (fun {_ _} h => Nat.ne_of_lt h)))
  have h : bs.length=2*as.length := by
    refine twice (lift m g) (fun xs => flip (stop m g) (lift m g xs)) e f
      (fun _ _ _ _ y => liftInj y) ?_ ?_ ?_
    · intro xs x ys y z
      have l := (forward (g:=g) ((a _).mp x)).1
      have r := (forward (g:=g) ((a _).mp y)).1
      exact liftInj ((back l).symm.trans ((congrArg (flip (stop m g)) z).trans (back r)))
    · exact fun _ x _ y => apart t ((a _).mp x) ((a _).mp y)
    intro ys
    simp only [a,b,bothWays]
  change (bs.length : Int)=2*(as.length : Int)
  rw [h];simp

#print axioms double
end Graph
end Layers
end EndTrim
