import PriceFaces
namespace Envelope
namespace Prices
open Copies MaxKey Residual
variable {I : Nat → Prop} {H G : Row} {u v w r t : Word} {i j d n : Nat}

open Cells
variable {x B : Nat}

theorem siteLive (h : I x) : Live H I [x] j ↔ Used I H x j := by
  constructor
  · rintro ⟨v,o,p⟩
    exact ⟨x::v,List.forall_mem_cons.mpr ⟨h,o⟩,by simp,p⟩
  rintro ⟨w,o,z,p⟩
  exact ⟨w.erase x,fun y m => o y (List.erase_subset m),(permPick (List.perm_cons_erase z)).mp p⟩

theorem siteBound (a : Pure I H G) (h : I x) :
    (∀ j, Used I H x j → dist H x j ≤ B) ↔
    (∀ j, Used I G x j → dist G x j ≤ B) := by
  have e := bounded (n:=B) (r:=[]) (u:=[x]) a (by simp [Over,h])
  simpa only [List.append_nil,siteLive h,cost,List.map_cons,List.map_nil,List.sum_cons,
    List.sum_nil,Nat.add_zero] using e

theorem siteMove (a : Pure I H G) (z : Used I H x i) (d : dist H x i ≠ dist G x i) :
    ∃ j k, Used I H x j ∧ Used I H x k ∧
      dist H x j < dist H x i ∧ dist H x i < dist H x k ∧
      dist G x j < dist G x i ∧ dist G x i < dist G x k := by
  have b := Cells.visible z
  obtain ⟨v,o,p⟩ := (siteLive b).mpr z
  have m : Over I ([x]++v) := List.forall_mem_cons.mpr ⟨b,o⟩
  obtain ⟨j,k,q,s,l⟩ := move (u:=[x]) (v:=v) a m p (by simpa [cost] using d)
  refine ⟨j,k,⟨_,longer m (fun _ h => List.mem_append_left _ h),by simp,q⟩,
    ⟨_,longer m (fun _ h => List.mem_append_right _ h),by simp,s⟩,?_⟩
  simpa [cost] using l

theorem span (a : Pure I H G) (z : Used I H x i) (d : dist H x i ≠ dist G x i) :
    ∃ j k, Used I H x j ∧ Used I H x k ∧ dist H x j + 3 ≤ dist H x k := by
  obtain ⟨j,k,e,f,l,r,_,_⟩ := siteMove a z d
  have b := Cells.visible z
  have o : Over I ([x]++[]) := by simp [Over,b]
  obtain ⟨u,v,h,g,m,n⟩ := sandwich (u:=[x]) (r:=[]) a o ((siteLive b).mpr ((invariant a).mp z))
  simp [cost] at m n
  rcases Nat.lt_or_gt_of_ne d with l'|r'
  · exact ⟨j,v,e,(siteLive b).mp g,by rcases n with w|⟨rfl,_⟩ <;> omega⟩
  exact ⟨u,k,(siteLive b).mp h,f,by rcases m with w|⟨rfl,_⟩ <;> omega⟩

#print axioms siteBound
#print axioms siteMove
#print axioms span
end Prices
end Envelope
