import Paint
import Probe
namespace Envelope
namespace Prune
variable {I : Nat → Prop} {E : Extension} {H G : Row} {w : Word}
  {p q : Paint} {x y c d u v : Nat}

theorem only (k : Narrow E 1) (f : E.fresh x)
    (a : y ∈ E.parents x) (b : d ∈ E.parents x) : y=d := by
  have h := k x f
  generalize E.parents x = l at a b h
  match l with
  | [] => simp at a
  | [_] => simp_all
  | _::_::_ => simp at h

/-- A fresh common candidate beats every old one strictly. -/
theorem nearer (k : Narrow E 1) (h : Separate I H E)
    (fc : E.fresh c) (od : ¬ E.fresh d)
    (a : Path E H x c u) (b : Path E H x d v) :
    ∃ t, Path E H x c t ∧ t < v := by
  induction a generalizing v with
  | old a => exact False.elim ((h.2 _ _ _ a).2 fc)
  | self f =>
    cases b with
    | old b => exact False.elim (h.1 _ (h.2 _ _ _ b).1 f)
    | self _ => contradiction
    | step _ _ _ => exact ⟨0,.self f,by omega⟩
  | step f m _ ih =>
    cases b with
    | old b => exact False.elim (h.1 _ (h.2 _ _ _ b).1 f)
    | self _ => contradiction
    | step _ n t =>
      cases only k f m n
      obtain ⟨j,r,z⟩ := ih fc t
      exact ⟨_,.step f m r,by omega⟩

theorem dominates (k : Narrow E 1) (h : Separate I H E)
    (fc : E.fresh c) (od : ¬ E.fresh d) (l : 0 < w.length)
    (a : Sum (Path E H) w c u) (b : Sum (Path E H) w d v) :
    ∃ t, Sum (Path E H) w c t ∧ t < v := by
  induction w generalizing u v with
  | nil => simp at l
  | cons x xs ih =>
    obtain ⟨j,m,s,t,e⟩ := a
    obtain ⟨i,n,r,z,g⟩ := b
    obtain ⟨a,f,b⟩ := nearer k h fc od s r
    have : ∃ y, Sum (Path E H) xs c y ∧ y ≤ n := by
      by_cases len : 0 < xs.length
      · obtain ⟨y,d,u⟩ := ih len t z
        exact ⟨y,d,by omega⟩
      · have : xs=[] := by simpa using len
        subst xs
        exact ⟨0,rfl,by omega⟩
    obtain ⟨y,q,hy⟩ := this
    exact ⟨a+y,⟨_,_,f,q,rfl⟩,by omega⟩

theorem freshWins (k : Narrow E 1) (sh : Separate I H E) (sg : Separate I G E)
    (fc : E.fresh c) (l : 0 < w.length) (a : Best (Path E H) w c u) :
    Best (Path E G) w c u := by
  have s : Sum (Path E G) w c u := freshSum sh fc a.1
  refine ⟨s,fun d v t => ?_⟩
  by_cases f : E.fresh d
  · exact a.2 d v (freshSum sg f t)
  obtain ⟨j,r,b⟩ := dominates k sg fc f l s t
  have := a.2 c j (freshSum sg fc r)
  unfold Before at *
  omega

theorem sameEntry (k : Narrow E 1) (h : Separate I H E)
    (a : Entry I E x c u) (b : Entry I E x d v) : c=d := by
  induction a generalizing v with
  | stop i =>
    cases b with
    | stop _ => rfl
    | step f _ _ => exact False.elim (h.1 _ i f)
  | step f m _ ih =>
    cases b with
    | stop i => exact False.elim (h.1 _ i f)
    | step _ n t =>
      cases only k f m n
      exact ih t

inductive Via (I : Nat → Prop) (E : Extension) : Word → Word → Prop
  | nil : Via I E [] []
  | cons {x i a w v} : Entry I E x i a → Via I E w v → Via I E (x::w) (i::v)

theorem viaUnique {a b : Word} (k : Narrow E 1) (h : Separate I H E)
    (s : Via I E w a) (t : Via I E w b) : a=b := by
  induction s generalizing b with
  | nil => cases t; rfl
  | cons m _ ih =>
    cases t with
    | cons n t =>
      rw [sameEntry k h m n,ih t]

theorem splitVia (sep : Separate I H E) (old : ¬ E.fresh c)
    (s : Sum (Path E H) w c n) :
    ∃ v a b, Via I E w v ∧ Over I v ∧ v.length = w.length ∧ Lift E w v a ∧ Sum H v c b ∧ n = a+b := by
  induction w generalizing n with
  | nil =>
    exact ⟨[],0,0,.nil,by simp [Over],rfl,by simp [Lift,Sum],rfl,s⟩
  | cons x xs ih =>
    obtain ⟨u,t,p,q,r⟩ := s
    obtain ⟨i,j,k,hi,l,h,eq⟩ := splitPath sep old p
    obtain ⟨v,a,b,via,o,len,lift,sum,eq'⟩ := ih q
    refine ⟨i::v,j+a,k+b,.cons l via,by simp [Over,hi]; exact o,by simp [len],?_,⟨k,b,h,sum,rfl⟩,by omega⟩
    intro G d m sm
    obtain ⟨u',v',h',t',eq''⟩ := sm
    exact ⟨_,_,glue l h',lift G d v' t',by omega⟩

def PureColor (I : Nat → Prop) (H G : Row) (p q : Paint) :=
  ∀ v, Over I v → Agree H G v p q

theorem ascend (sh : Separate I H E) (old : ¬ E.fresh c)
    (a : Picks (Path E H) w c) :
    ∃ v t, Via I E w v ∧ Over I v ∧ Lift E w v t ∧ Picks H v c := by
  obtain ⟨l,n,s,b⟩ := a
  obtain ⟨v,t,m,r,o,e,j,i,g⟩ := splitVia sh old s
  refine ⟨v,t,r,o,j,by omega,m,i,fun d k z => ?_⟩
  have := b d _ (j H d k z)
  unfold Before at *
  omega

theorem uniquePick (a : Picks H w c) (b : Picks H w d) : c=d := by
  obtain ⟨_,_,s,t⟩ := a
  obtain ⟨_,_,j,k⟩ := b
  have := t _ _ j
  have := k _ _ s
  unfold Before at *
  omega

theorem unaryForward (k : Narrow E 1) (sh : Separate I H E) (sg : Separate I G E)
    (paint : ∀ x, E.fresh x → p x=q x) (agree : PureColor I H G p q)
    {b} (s : See (Path E H) w p b) : See (Path E G) w q b := by
  obtain ⟨c,win,rfl⟩ := s
  have l := win.1
  by_cases f : E.fresh c
  · obtain ⟨_,n,a⟩ := win
    exact ⟨c,⟨l,n,freshWins k sh sg f (by omega) a⟩,(paint c f).symm⟩
  obtain ⟨v,t,r,o,j,b⟩ := ascend sh f win
  obtain ⟨i,⟨li,m,h⟩,e⟩ := (agree v o (p c)).mp ⟨c,b,rfl⟩
  obtain ⟨d,n,a⟩ := attain (j G i m h.1)
  have z : Picks (Path E G) w d := ⟨l,n,a⟩
  by_cases g : E.fresh d
  · have y : Picks (Path E H) w d := ⟨l,n,freshWins k sg sh g (by omega) a⟩
    exact False.elim (f (uniquePick y win ▸ g))
  obtain ⟨v',_,r',_,_,b'⟩ := ascend sg g z
  cases viaUnique k sh r r'
  have u := uniquePick b' (show Picks G v i from ⟨li,m,h⟩)
  exact ⟨d,z,u ▸ e⟩

def empty : Extension := ⟨fun _ => False,fun _ => []⟩

theorem noPath (H : Row) : Path empty H = H := by
  funext i c n
  apply propext
  refine ⟨fun s => ?_,Path.old⟩
  cases s with
  | old a => exact a
  | self f | step f _ _ => exact False.elim f

theorem unary {B} (h : Bound I H B) (g : Bound I G B)
    {allow : (Nat → Prop) → Prop} (base : allow empty.fresh)
    (same : ∀ f, allow f → ∀ x, f x → p x=q x) :
    Tests I H G p q allow (fun E => Narrow E 1) ↔ PureColor I H G p q := by
  constructor
  · intro tr v o
    have l : Legal I empty := ⟨⟨0,fun _ f => False.elim f⟩,id,fun _ f => False.elim f⟩
    have sep : ∀ {J}, Bound I J B → Separate I J empty :=
      fun a => ⟨fun _ _ f => f,fun x i n t => ⟨(a.row x i n t).1,fun f => f⟩⟩
    have := tr empty l (sep h) (sep g) base (fun _ f => False.elim f) v
      (fun x m => Or.inl (o x m))
    rwa [noPath,noPath] at this
  · intro a E _ sh sg f k w _ b
    exact ⟨unaryForward k sh sg (same _ f) a,
      unaryForward k sg sh (fun x z => (same _ f x z).symm)
        (fun v o c => (a v o c).symm)⟩

#print axioms unary
end Prune
end Envelope
