import PriceMove
namespace Envelope
namespace Prices
open Copies MaxKey Residual
variable {I : Nat → Prop} {H G : Row} {u v w r t : Word} {i j d n : Nat}

theorem left (a : Pure I H G) (o : Over I w) (p : Picks H w i)
    (h : u ⊆ w) (y : Picks H (w++u) j) :
    cost H u j < cost G u i ∨ (j=i ∧ cost H u j = cost G u i) := by
  obtain ⟨b,f⟩ := agree a o p
  obtain ⟨c,g⟩ := agree a (longer o h) y
  have z := ((pick p.1).mp p).2 j ((eligible h).mp ((pick y.1).mp y).1)
  have q := ((pick c.1).mp c).2 i ((eligible h).mpr ((pick b.1).mp b).1)
  simp only [added,Before] at z q g
  omega

theorem right (a : Pure I H G) (o : Over I (u++v)) (p : Picks H (u++v) i)
    (y : Picks H ((u++v)++v) j) :
    cost G u i < cost H u j ∨ (j=i ∧ cost H u j = cost G u i) := by
  have h : v ⊆ u++v := fun _ m => List.mem_append_right _ m
  obtain ⟨b,f⟩ := agree a o p
  obtain ⟨c,g⟩ := agree a (longer o h) y
  have z := ((pick p.1).mp p).2 j ((eligible h).mp ((pick y.1).mp y).1)
  have q := ((pick c.1).mp c).2 i ((eligible h).mpr ((pick b.1).mp b).1)
  simp only [added,Before] at z q g f
  omega

theorem symmetric (a : Pure I H G) : Pure I G H :=
  fun w o l i n => (a w o l i n).symm

theorem live (a : Pure I H G) (o : Over I w) : Live H I w i ↔ Live G I w i := by
  have ox : ∀ t, Over I t → Over I (w++t) :=
    fun t v x m => (List.mem_append.mp m).elim (o x) (v x)
  exact ⟨fun ⟨t,v,p⟩ => ⟨t,v,(agree a (ox t v) p).1⟩,
    fun ⟨t,v,p⟩ => ⟨t,v,(agree (symmetric a) (ox t v) p).1⟩⟩

theorem sandwich (a : Pure I H G) (o : Over I (u++r)) (z : Live G I (u++r) i) :
    ∃ j d, Live H I (u++r) j ∧ Live H I (u++r) d ∧
      (cost H u j < cost G u i ∨ (j=i ∧ cost H u j = cost G u i)) ∧
      (cost G u i < cost H u d ∨ (d=i ∧ cost H u d = cost G u i)) := by
  obtain ⟨t,f,p⟩ := (live a o).mpr z
  have y : Over I ((u++r)++t) := fun x m => (List.mem_append.mp m).elim (o x) (f x)
  rw [List.append_assoc] at p y
  have l : u ⊆ u++(r++t) := fun _ m => List.mem_append_left _ m
  have b : r++t ⊆ u++(r++t) := fun _ m => List.mem_append_right _ m
  obtain ⟨j,w⟩ := extend p l
  obtain ⟨d,v⟩ := extend p b
  refine ⟨j,d,⟨t++u,?_,by simpa only [List.append_assoc] using w⟩,
    ⟨t++(r++t),?_,by simpa only [List.append_assoc] using v⟩,left a y p l w,right a y p v⟩
  · exact fun x m => (List.mem_append.mp m).elim (f x) (fun g => y x (l g))
  exact fun x m => (List.mem_append.mp m).elim (f x) (fun g => y x (b g))

#print axioms sandwich
end Prices
end Envelope
