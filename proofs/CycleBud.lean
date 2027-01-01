import CycleBlind
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

def bud (B x : Nat) : Extension where
  fresh z := z=B
  parents _ := [x]

theorem budLegal (p : I x) : Legal I (bud B x) := by
  refine ⟨⟨B+1,by simp [bud]⟩,id,?_⟩
  intro _ _ y t
  simp [bud] at t
  exact .inl (t ▸ p)

theorem budSep (h : Bound I H B) : Separate I H (bud B x) :=
  Leaves.sep h (by simp [Leaves.Late,bud])

theorem budFit (l : 1≤d) : Fits d (bud B x).fresh :=
  ⟨[B],l,by simp [bud]⟩

theorem budPath (p : I x) (h : Bound I H B) :
    Path (bud B x) H B c n ↔ c=B ∧ n=0 ∨ ∃ i, H x c i ∧ n=i+1 := by
  rw [branch (budSep h) (show (bud B x).fresh B from rfl)]
  simp only [show (bud B x).parents B=[x] from rfl,List.mem_singleton,exists_eq_left,
    fromOld (budSep h) p]

theorem budSum (p : I x) (q : I y) (h : Bound I H B) :
    Sum (Path (bud B x) H) [B,y] c n ↔ ∃ t, Sum H [x,y] c t ∧ n=t+1 := by
  simp only [Sum,budPath p h,fromOld (budSep h) q]
  constructor
  · rintro ⟨u,v,r,⟨i,j,g,e,b⟩,a⟩
    have := (h.row _ _ _ g).2
    rcases r with ⟨_,_⟩|⟨z,t,k⟩
    · omega
    exact ⟨z+v,⟨z,v,t,⟨i,j,g,e,b⟩,rfl⟩,by omega⟩
  rintro ⟨t,⟨u,v,r,s,e⟩,a⟩
  exact ⟨u+1,v,.inr ⟨u,r,rfl⟩,s,by omega⟩

theorem offset (l : u.length=v.length)
    (a : ∀ c n, Sum H u c n ↔ ∃ t, Sum G v c t ∧ n=t+i) :
    Picks H u c ↔ Picks G v c := by
  constructor
  · rintro ⟨b,_,r⟩
    obtain ⟨t,q,e⟩ := (a _ _).mp r.1
    refine ⟨by omega,t,q,?_⟩
    intro d j z
    have := r.2 d (j+i) ((a _ _).mpr ⟨j,z,rfl⟩)
    unfold Before at this ⊢
    omega
  rintro ⟨b,t,q⟩
  refine ⟨by omega,t+i,(a _ _).mpr ⟨t,q.1,rfl⟩,?_⟩
  intro d j z
  obtain ⟨_,y,rfl⟩ := (a _ _).mp z
  have := q.2 _ _ y
  unfold Before at this ⊢
  omega

#print axioms budLegal
#print axioms budSep
#print axioms budFit
#print axioms budPath
#print axioms budSum
#print axioms offset
end HistoryAcyclic
end Envelope
