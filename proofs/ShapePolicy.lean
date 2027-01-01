import BudgetLaw
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

def Named (w : Word) (f : Nat → Nat) :=
  ∀ x∈w, ∀ y∈w, f x=f y → x=y

def Mixed (w : Word) := ∃ x∈w, ∃ y∈w, x≠y

def Seen (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ f, Named w f → Over (fun x => I x ∨ E.fresh x) (w.map f) →
      Same (Path E H) (Path E G) (w.map f)

def Face (w v : Word) := v=w ∨ ∃ P, v=w.eraseDups.filter P

def Scores (I : Nat → Prop) (H G : Row) (v : Word) :=
  ∀ F, Over I (v.map F) → Exact H G (v.map F)

def Key (I : Nat → Prop) (H G : Row) (w : Word) :=
  Leaves.ReachEq I H G ∧ ∀ v, Face w v → Mixed v → Scores I H G v

theorem two (h : Mixed w) : 2≤w.length := by
  rcases h with ⟨x,p,y,q,n⟩
  match w with
  | [] => simp at p
  | [_] => simp_all
  | _::_::_ => simp

theorem mix (u : w.Nodup) (l : 2≤w.length) : Mixed w := by
  match w with
  | [] | [_] => simp at l
  | x::y::v => exact ⟨x,by simp,y,by simp,fun e => (List.nodup_cons.mp u).1 (by simp [e])⟩

theorem ordered (a : Named w f) :
    (w.map f).eraseDups=w.eraseDups.map f := by
  generalize hn : w.length = n
  induction n using Nat.strongRecOn generalizing w with
  | ind n ih =>
   cases w with
   | nil => rfl
   | cons x w =>
    rw [List.map_cons,List.eraseDups_cons,List.eraseDups_cons,List.map_cons,List.filter_map]
    have e : w.filter ((fun y => !(y == f x)) ∘ f) = w.filter (fun y => !(y == x)) := by
      apply List.filter_congr
      intro y hy
      have b : f y = f x ↔ y=x := ⟨a _ (by simp [hy]) _ (by simp),by rintro rfl;rfl⟩
      apply Bool.eq_iff_iff.mpr
      simp [b]
    have t := List.length_filter_le (fun y => !(y == x)) w
    rw [List.length_cons] at hn
    rw [e,ih _ (by omega : (w.filter fun y => !(y == x)).length<n) (w:=w.filter (fun y => !(y == x))) ?_ rfl]
    intro y hy z hz
    exact a _ (List.mem_cons_of_mem _ (List.mem_filter.mp hy).1)
      _ (List.mem_cons_of_mem _ (List.mem_filter.mp hz).1)

#print axioms mix
#print axioms ordered
end HistoryShape
end Envelope
