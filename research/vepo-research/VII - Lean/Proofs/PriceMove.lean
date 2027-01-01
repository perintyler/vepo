import CapFocus
namespace Envelope
namespace Prices
open Copies MaxKey Residual
variable {I : Nat → Prop} {H G : Row} {u v w r t : Word} {i j d n : Nat}

theorem extend (p : Picks H w i) (h : v ⊆ w) : ∃ j, Picks H (w++v) j := by
  obtain ⟨j,m,z⟩ := attain (realize ((eligible h).mpr ((pick p.1).mp p).1))
  have := p.1
  exact ⟨j,by simp;omega,m,z⟩

theorem change (p : Picks H w i) (h : v ⊆ w) (q : Picks H (w++v) j) (e : i ≠ j) :
    cost H v j < cost H v i ∧ cost H w i ≤ cost H w j := by
  obtain ⟨a,b⟩ := (pick p.1).mp p
  obtain ⟨c,d⟩ := (pick q.1).mp q
  have x := b j ((eligible h).mp c)
  have y := d i ((eligible h).mpr a)
  simp only [added,Before] at x y
  omega

theorem up (p : Picks H (u++v) i) (q : Picks H ((u++v)++v) j) (e : i ≠ j) :
    cost H u i < cost H u j := by
  have z := change p (fun _ m => List.mem_append_right _ m) q e
  simp only [added] at z
  omega

theorem agree (a : Pure I H G) (o : Over I w) (p : Picks H w i) :
    Picks G w i ∧ cost H w i = cost G w i := by
  have z := (a w o p.1 i _).mp (rawCost p)
  have q : Picks G w i := ⟨p.1,_,z⟩
  have t := z.2 _ _ (rawCost q).1
  have := lower z.1
  unfold Before at t
  exact ⟨q,by omega⟩

theorem longer (o : Over I w) (h : v ⊆ w) : Over I (w++v) :=
  fun x m => o x ((List.mem_append.mp m).elim id (fun y => h y))

theorem move (a : Pure I H G) (o : Over I (u++v)) (p : Picks H (u++v) i)
    (e : cost H u i ≠ cost G u i) :
    ∃ j d, Picks H ((u++v)++u) j ∧ Picks H ((u++v)++v) d ∧
      cost H u j < cost H u i ∧ cost H u i < cost H u d ∧
      cost G u j < cost G u i ∧ cost G u i < cost G u d := by
  have l : u ⊆ u++v := fun _ m => List.mem_append_left _ m
  have r : v ⊆ u++v := fun _ m => List.mem_append_right _ m
  obtain ⟨j,y⟩ := extend p l
  obtain ⟨d,z⟩ := extend p r
  obtain ⟨b,f⟩ := agree a o p
  obtain ⟨c,g⟩ := agree a (longer o l) y
  obtain ⟨t,h⟩ := agree a (longer o r) z
  have s : i ≠ j := by
    rintro rfl
    simp only [added] at f g
    omega
  have q : i ≠ d := by
    rintro rfl
    simp only [added] at f h
    omega
  exact ⟨j,d,y,z,(change p l y s).1,up p z q,(change b l c s).1,up b t q⟩

#print axioms move
end Prices
end Envelope
