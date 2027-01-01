import MenuZero
namespace Envelope
namespace LiteralTest
namespace Menus
namespace Sharp
variable {p q i c n : Nat} {ts : List Item}

def solo : Item → Prop
  | .old _ => True
  | .site a b => a=b

def charge (p i : Nat) := if i=3 then p else 0
def delta (p : Nat) : Item → Nat
  | .old i => charge p i
  | .site a _ => charge p a.i

theorem price (q : Nat) (d : c=1 ∨ c=2) (r : table p i c n) :
    ∃ m, table q i c m ∧ n+charge q i=m+charge p i := by
  unfold table at *
  unfold charge
  by_cases h : i=3
  · simp only [h,ite_true]
    rcases d with b|b
    · exact ⟨1+q,by simp;omega⟩
    exact ⟨6+q,by simp;omega⟩
  simp only [ite_eq_right h]
  exact ⟨n,by omega⟩

theorem shift (q : Nat) (d : c=1 ∨ c=2) {t : Item} (u : solo t)
    (r : fare V (table p) t c n) :
    ∃ m, fare V (table q) t c m ∧ n+delta q t=m+delta p t := by
  cases t with
  | old i => exact price q d r
  | site a b =>
    have : a=b := u
    subst b
    simp only [fare,or_self,route,delta] at *
    obtain ⟨k,h,rfl⟩ := r
    have s : table p a.i c k := h.resolve_right (by unfold V;omega)
    obtain ⟨j,f,g⟩ := price q d s
    exact ⟨_,⟨j,Or.inl f,rfl⟩,by omega⟩

def fee (p : Nat) (ts : List Item) := (ts.map (delta p)).sum

theorem pay (q : Nat) (d : c=1 ∨ c=2) (u : ∀ t∈ts, solo t)
    (r : total V (table p) ts c n) :
    ∃ m, total V (table q) ts c m ∧ n+fee q ts=m+fee p ts := by
  induction ts generalizing n with
  | nil => exact ⟨n,r,rfl⟩
  | cons t ts ih =>
    obtain ⟨a,b,h,v,rfl⟩ := r
    obtain ⟨w,y,l⟩ := shift q d (u _ (by simp)) h
    obtain ⟨e,f,g⟩ := ih (fun _ i => u _ (by simp [i])) v
    refine ⟨_,⟨w,e,y,f,rfl⟩,?_⟩
    simp only [fee,List.map_cons,List.sum_cons] at *
    omega

theorem anchor (a : Item.old 0∈ts) (r : total V (table p) ts c n) : c=1 ∨ c=2 := by
  induction ts generalizing n with
  | nil => simp at a
  | cons t ts ih =>
    obtain ⟨i,j,h,v,_⟩ := r
    rcases List.mem_cons.mp a with rfl|b
    · simp [fare,table] at h
      omega
    exact ih b v

theorem anchored (q : Nat) (u : ∀ t∈ts, solo t) (a : Item.old 0∈ts)
    (r : win V (table p) ts c) : win V (table q) ts c := by
  obtain ⟨l,k,h,b⟩ := r
  obtain ⟨j,v,e⟩ := pay q (anchor a h) u h
  refine ⟨l,j,v,?_⟩
  intro i m t
  obtain ⟨w,y,f⟩ := pay p (anchor a t) u t
  have g := b _ _ y
  unfold Before at *
  omega

theorem singles (p q : Nat) (ts : List Item) (u : ∀ t∈ts, solo t) (c : Nat) :
    win V (table p) ts c ↔ win V (table q) ts c := by
  by_cases a : Item.old 0∈ts
  · exact ⟨anchored q u a,anchored p u a⟩
  exact ⟨without q a,without p a⟩

#print axioms singles
end Sharp
end Menus
end LiteralTest
end Envelope
