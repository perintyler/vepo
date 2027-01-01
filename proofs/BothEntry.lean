import LineSharp
namespace Envelope
namespace HistoryBoth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

def SeenOne (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E → Prune.Narrow E 1 →
    ∀ f, Named w f → Over (fun x => I x ∨ E.fresh x) (w.map f) →
      Same (Path E H) (Path E G) (w.map f)

def Winners (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ F, Over I (w.map F) → ∀ i, Picks H (w.map F) i ↔ Picks G (w.map F) i

def IDKey (I : Nat → Prop) (H G : Row) (w : Word) :=
  Leaves.ReachEq I H G ∧ ∀ v, Face w v → Mixed v → Winners I H G v

theorem entryMap (k : Prune.Narrow E 1) (s : Separate I H E) :
    ∃ F : Nat → Nat, ∀ w v, Prune.Via I E w v → w.map F=v := by
  classical
  have d : ∀ i, ∃ j, ∀ x n, Entry I E i x n → j=x := by
    intro i
    by_cases p : ∃ j n, Entry I E i j n
    · obtain ⟨j,_,t⟩ := p
      exact ⟨j,fun _ _ r => Prune.sameEntry k s t r⟩
    exact ⟨0,fun _ _ r => (p ⟨_,_,r⟩).elim⟩
  refine ⟨fun i => Classical.choose (d i),?_⟩
  intro w v u
  induction u with
  | nil => rfl
  | cons a _ ih =>
    rw [List.map_cons,ih]
    exact congrArg (fun j => j :: _) (Classical.choose_spec (d _) _ _ a)

variable {f : Nat → Nat}

theorem forward (k : Prune.Narrow E 1) (s : Separate I H E) (r : Separate I G E)
    (h : Winners I H G w) (p : Picks (Path E H) (w.map f) i) :
    Picks (Path E G) (w.map f) i := by
  have l := p.1
  by_cases e : E.fresh i
  · obtain ⟨_,n,b⟩ := p
    exact ⟨l,n,Prune.freshWins k s r e (by omega) b⟩
  obtain ⟨v,t,a,o,j,b⟩ := Prune.ascend s e p
  obtain ⟨F,y⟩ := entryMap k s
  have z := y _ _ a
  rw [List.map_map] at z
  have g : Picks G v i := by
    rw [← z] at o b ⊢
    exact (h _ o _).mp b
  obtain ⟨_,n,u⟩ := g
  obtain ⟨d,m,q⟩ := attain (j G i n u.1)
  have win : Picks (Path E G) (w.map f) d := ⟨l,m,q⟩
  by_cases b' : E.fresh d
  · have old : Picks (Path E H) (w.map f) d := ⟨l,m,Prune.freshWins k r s b' (by omega) q⟩
    exact (e (Prune.uniquePick old p ▸ b')).elim
  obtain ⟨v',_,a',_,_,y'⟩ := Prune.ascend r b' win
  cases Prune.viaUnique k s a a'
  exact (Prune.uniquePick y' ⟨b.1,n,u⟩) ▸ win

#print axioms entryMap
#print axioms forward
end HistoryBoth
end Envelope
