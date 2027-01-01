import Envelope
namespace Envelope

/-- A common finite upper cut in the lexical order. Only interface rows
    are present. Diagonal conditions are unnecessary for score recovery. -/
structure Bound (I : Nat → Prop) (H : Row) (B : Nat) : Prop where
  visible : ∀ x, I x → x < B
  row : ∀ x c n, H x c n → I x ∧ c < B

variable {I : Nat → Prop} {H G : Row} {B s a x c n : Nat} {w : Word}

/-- Root B, unary chain B+1 through B+s, one special child then one
    ordinary child per visible label. The special position is never reused. -/
def tailID (B s x : Nat) := B+s+2+x
def probe (I : Nat → Prop) (B s a : Nat) : Extension where
  fresh z := (B ≤ z ∧ z ≤ B+s+1) ∨ ∃ x, I x ∧ z = tailID B s x
  parents z := if z = B then [] else if z ≤ B+s then [z-1]
    else if z = B+s+1 then [a,B+s] else [z-(B+s+2),B]

def test (B s : Nat) (w : Word) := (B+s+1) :: w.map (tailID B s)

theorem lawful (h : Bound I H B) (ia : I a) :
    Legal I (probe I B s a) := by
  have ha := h.visible a ia
  constructor
  · refine ⟨B+s+2+B,fun z f => ?_⟩
    rcases f with _|⟨i,hi,rfl⟩
    · omega
    · have := h.visible i hi
      unfold tailID; omega
  · refine ⟨id,fun z f => ?_⟩
    rcases f with ⟨l,u⟩|⟨i,hi,rfl⟩
    · simp only [probe, id]
      split
      · simp
      split
      · simp only [List.mem_singleton]; rintro y rfl
        exact Or.inr ⟨Or.inl (by omega),by omega⟩
      · have : z = B+s+1 := by omega
        simp only [ite_eq_left this,List.mem_cons,List.not_mem_nil,or_false]
        rintro y (rfl|rfl)
        · exact Or.inl ia
        · exact Or.inr ⟨Or.inl (by omega),by omega⟩
    · simp only [probe,tailID,id,ite_eq_right (show B+s+2+i ≠ B by omega),
        ite_eq_right (show ¬ B+s+2+i ≤ B+s by omega),
        ite_eq_right (show B+s+2+i ≠ B+s+1 by omega), Nat.add_sub_cancel_left,
        List.mem_cons,List.not_mem_nil,or_false]
      rintro y (rfl|rfl)
      · exact Or.inl hi
      · exact Or.inr ⟨Or.inl (by omega),by omega⟩

theorem high (f : (probe I B s a).fresh x) : B ≤ x := by
  rcases f with h|⟨i,_,rfl⟩
  · exact h.1
  · unfold tailID; omega

theorem apart (h : Bound I H B) : Separate I H (probe I B s a) := by
  constructor
  · exact fun z hz f => Nat.not_le_of_gt (h.visible z hz) (high f)
  · intro z i k r
    obtain ⟨u,v⟩ := h.row z i k r
    exact ⟨u,fun f => Nat.not_le_of_gt v (high f)⟩

theorem fromOld {E : Extension} (sh : Separate I H E) (ix : I x) :
    Path E H x c n ↔ H x c n := by
  refine ⟨fun p => ?_,Path.old⟩
  cases p with
  | old h => exact h
  | self f | step f _ _ => exact False.elim (sh.1 _ ix f)

theorem branch {E : Extension} (sh : Separate I H E) (f : E.fresh x) :
    Path E H x c n ↔ (c=x ∧ n=0) ∨
      ∃ y ∈ E.parents x, ∃ k, Path E H y c k ∧ n=k+1 := by
  constructor
  · intro p
    cases p with
    | old h => exact False.elim (sh.1 _ (sh.2 _ _ _ h).1 f)
    | self _ => exact Or.inl ⟨rfl,rfl⟩
    | step _ m p => exact Or.inr ⟨_,m,_,p,rfl⟩
  · rintro (⟨rfl,rfl⟩|⟨_,m,_,p,rfl⟩)
    · exact .self f
    · exact .step f m p

theorem chain (h : Bound I H B) {j} (le : j ≤ s) :
    Path (probe I B s a) H (B+j) c n ↔ B ≤ c ∧ c+n = B+j := by
  induction j generalizing n with
  | zero =>
    rw [branch (apart h) (Or.inl (by omega))]
    simp [probe]
    omega
  | succ j ih =>
    rw [branch (apart h) (Or.inl (by omega))]
    have pp : (probe I B s a).parents (B+(j+1)) = [B+j] := by
      simp [probe, show B+j+1 ≠ B by omega, show B+j+1 ≤ B+s by omega,
        ← Nat.add_assoc]
    rw [pp]
    simp only [List.mem_singleton,exists_eq_left,ih (by omega)]
    constructor
    · rintro (h'|⟨k,h',r⟩) <;> omega
    · intro h'
      by_cases z : n = 0
      · left; omega
      · exact Or.inr ⟨n-1,by omega,by omega⟩

theorem headPath (h : Bound I H B) (ia : I a) :
    Path (probe I B s a) H (B+s+1) c n ↔
      (B ≤ c ∧ c+n=B+s+1) ∨ ∃ k, H a c k ∧ n=k+1 := by
  rw [branch (apart h) (Or.inl (by omega))]
  have pp : (probe I B s a).parents (B+s+1) = [a,B+s] := by
    simp [probe, show B+s+1 ≠ B by omega]
  rw [pp]
  simp only [List.mem_cons,List.not_mem_nil,or_false]
  constructor
  · rintro (u|⟨y,rfl|rfl,k,p,r⟩)
    · left; omega
    · exact Or.inr ⟨k,(fromOld (apart h) ia).mp p,r⟩
    · have := (chain h (Nat.le_refl s)).mp p
      left; omega
  · rintro (u|⟨k,p,r⟩)
    · by_cases z : n=0
      · left; omega
      · exact Or.inr ⟨B+s,Or.inr rfl,n-1,(chain h (Nat.le_refl s)).mpr (by omega),by omega⟩
    · exact Or.inr ⟨a,Or.inl rfl,k,.old p,r⟩

theorem tailPath (h : Bound I H B) (ix : I x) :
    Path (probe I B s a) H (tailID B s x) c n ↔
      (c=tailID B s x ∧ n=0) ∨ (c=B ∧ n=1) ∨ ∃ k, H x c k ∧ n=k+1 := by
  rw [branch (apart h) (Or.inr ⟨x,ix,rfl⟩)]
  have pp : (probe I B s a).parents (tailID B s x) = [x,B] := by
    simp [probe, tailID, show B+s+2+x ≠ B by omega, show ¬ B+s+2+x ≤ B+s by omega,
      show B+s+2+x ≠ B+s+1 by omega]
  rw [pp]
  simp only [List.mem_cons,List.not_mem_nil,or_false]
  apply or_congr_right
  constructor
  · rintro ⟨y,rfl|rfl,k,p,r⟩
    · exact Or.inr ⟨k,(fromOld (apart h) ix).mp p,r⟩
    · have := (chain h (Nat.zero_le s)).mp p
      left; omega
  · rintro (⟨rfl,rfl⟩|⟨k,p,r⟩)
    · exact ⟨_,Or.inr rfl,0,.self (Or.inl (by omega)),rfl⟩
    · exact ⟨x,Or.inl rfl,k,.old p,r⟩

theorem tailSum (h : Bound I H B) (o : Over I w) (small : c ≤ B+s+1) :
    Sum (Path (probe I B s a) H) (w.map (tailID B s)) c n ↔
    (c=B ∧ n=w.length) ∨ (c<B ∧ ∃ m, Sum H w c m ∧ n=w.length+m) ∨
      (w=[] ∧ n=0) := by
  induction w generalizing n with
  | nil => simp [Sum]; omega
  | cons x xs ih =>
    have ix := o x (by simp)
    have ox : Over I xs := fun i m => o i (by simp [m])
    simp only [List.map_cons,Sum,List.length_cons,List.cons_ne_nil,false_and,or_false,
      tailPath h ix, ih ox]
    constructor
    · rintro ⟨u,v,(p|p|⟨k,p,r⟩),q,t⟩
      · unfold tailID at p; omega
      · left; rcases q with q|q|⟨rfl,z⟩
        · omega
        · omega
        · simp only [List.length_nil]; omega
      · have lt := (h.row _ _ _ p).2
        right
        obtain ⟨l,sl,el⟩ : ∃ l, Sum H xs c l ∧ v=xs.length+l := by
          rcases q with q|⟨_,q⟩|⟨rfl,z⟩
          · omega
          · exact q
          · exact ⟨0,rfl,z⟩
        exact ⟨lt,k+l,⟨k,l,p,sl,rfl⟩,by omega⟩
    · rintro (⟨rfl,r⟩|⟨lt,m,⟨k,l,p,q,t⟩,r⟩)
      · exact ⟨1,xs.length,Or.inr (Or.inl ⟨rfl,rfl⟩),Or.inl ⟨rfl,rfl⟩,by omega⟩
      · exact ⟨k+1,xs.length+l,Or.inr (Or.inr ⟨k,p,rfl⟩),
          Or.inr (Or.inl ⟨lt,l,q,rfl⟩),by omega⟩

theorem probeSum (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w ≠ []) :
    Sum (Path (probe I B s a) H) (test B s w) c n ↔
      (c=B ∧ n=w.length+1+s) ∨ (c<B ∧ ∃ m, Sum H (a::w) c m ∧ n=w.length+1+m) := by
  simp only [test, Sum, headPath h ia]
  constructor
  · rintro ⟨u,v,(p|⟨k,p,r⟩),q,t⟩
    · have := (tailSum h o (show c ≤ B+s+1 by omega)).mp q
      left; rcases this with q|q|q; · omega
      · omega
      · exact False.elim (ne q.1)
    · have lt := (h.row _ _ _ p).2
      rcases (tailSum h o (show c ≤ B+s+1 by omega)).mp q with b|⟨_,l,sl,el⟩|e
      · omega
      · exact Or.inr ⟨lt,k+l,⟨k,l,p,sl,rfl⟩,by omega⟩
      · exact False.elim (ne e.1)
  · rintro (⟨rfl,t⟩|⟨lt,m,⟨k,l,p,q,r⟩,t⟩)
    · exact ⟨s+1,w.length,Or.inl (by omega),
        (tailSum h o (by omega)).mpr (Or.inl ⟨rfl,rfl⟩),by omega⟩
    · exact ⟨k+1,w.length+l,Or.inr ⟨k,p,rfl⟩,
        (tailSum h o (by omega)).mpr (Or.inr (Or.inl ⟨lt,l,q,rfl⟩)),by omega⟩

/-- A root ranked after all old IDs wins strictly below the old cost.
    Hence even the visible winning ID answers a threshold query. -/
theorem threshold (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w ≠ []) (lt : c < B) :
    Picks (Path (probe I B s a) H) (test B s w) c ↔
      ∃ m, Best H (a::w) c m ∧ m ≤ s := by
  constructor
  · rintro ⟨_,n,sn,lo⟩
    rcases (probeSum h ia o ne).mp sn with p|⟨_,m,sm,em⟩
    · omega
    have root := lo B (w.length+1+s) ((probeSum h ia o ne).mpr (Or.inl ⟨rfl,rfl⟩))
    refine ⟨m,⟨sm,fun d k sk => ?_⟩,by unfold Before at root; omega⟩
    have small : d < B := by
      obtain ⟨_,_,p,_,_⟩ := sk
      exact (h.row _ _ _ p).2
    have := lo d (w.length+1+k) ((probeSum h ia o ne).mpr (Or.inr ⟨small,k,sk,rfl⟩))
    unfold Before at *
    omega
  · rintro ⟨m,⟨sm,lo⟩,le⟩
    refine ⟨by simp [test]; cases w <;> simp_all,w.length+1+m,
      (probeSum h ia o ne).mpr (Or.inr ⟨lt,m,sm,rfl⟩),fun d k sk => ?_⟩
    rcases (probeSum h ia o ne).mp sk with p|⟨_,l,sl,r⟩
    · unfold Before; omega
    · have := lo d l sl
      unfold Before at *
      omega

def Trials (I : Nat → Prop) (H G : Row) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ w, Over (fun x => I x ∨ E.fresh x) w → ∀ c,
      Picks (Path E H) w c ↔ Picks (Path E G) w c

theorem below (h : Bound I H B) (g : Bound I G B) (tr : Trials I H G)
    (ia : I a) (o : Over I w) (ne : w ≠ []) (lt : c < B) :
    (∃ m, Best H (a::w) c m ∧ m ≤ s) ↔ (∃ m, Best G (a::w) c m ∧ m ≤ s) := by
  rw [← threshold h ia o ne lt, ← threshold g ia o ne lt]
  apply tr _ (lawful h ia) (apart h) (apart g)
  intro z m
  right
  simp only [test,List.mem_cons,List.mem_map] at m
  rcases m with rfl|⟨y,my,rfl⟩
  · exact Or.inl (by omega)
  · exact Or.inr ⟨y,o _ my,rfl⟩

theorem recover (h : Bound I H B) (g : Bound I G B) (tr : Trials I H G)
    (ia : I a) (o : Over I w) (ne : w ≠ []) (win : Best H (a::w) c n) :
    Best G (a::w) c n := by
  have lt : c < B := by
    obtain ⟨_,_,p,_,_⟩ := win.1
    exact (h.row _ _ _ p).2
  obtain ⟨m,bm,le⟩ := (below h g tr ia o ne lt (s := n)).mp ⟨n,win,Nat.le_refl _⟩
  obtain ⟨k,bk,r⟩ := (below h g tr ia o ne lt (s := m)).mpr ⟨m,bm,Nat.le_refl _⟩
  have lo := win.2 _ _ bk.1
  unfold Before at lo
  rwa [show n=m by omega]

theorem equivalence (h : Bound I H B) (g : Bound I G B) :
    Trials I H G ↔ Pure I H G := by
  constructor
  · intro tr v o len i k
    cases v with
    | nil => simp at len
    | cons a w =>
      have ia := o a (by simp)
      have ow : Over I w := fun x m => o x (by simp [m])
      have ne : w ≠ [] := by intro e; simp [e] at len
      have rev : Trials I G H := fun E l sg sh v t d => (tr E l sh sg v t d).symm
      exact ⟨recover h g tr ia ow ne,recover g h rev ia ow ne⟩
  · intro eq E _ sh sg v _ i
    exact and_congr_right fun len => exists_congr fun k => extend sh sg eq len i k

#print axioms threshold
#print axioms equivalence
end Envelope
