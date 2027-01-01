import SharpLimit
namespace Envelope
namespace HistorySharp
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem liftPick (k : Prune.Narrow E 1) (s : Separate I H E) (r : Separate I G E)
    (h : ∀ v, Prune.Via I E w v → Over I v → 2≤v.length → Picks H v i → Picks G v i) (p : Picks (Path E H) w i) :
    Picks (Path E G) w i := by
  have l := p.1
  by_cases e : E.fresh i
  · obtain ⟨_,n,b⟩ := p
    exact ⟨l,n,Prune.freshWins k s r e (by omega) b⟩
  obtain ⟨v,t,a,o,j,b⟩ := Prune.ascend s e p
  have g := h v a o b.1 b
  obtain ⟨_,n,u⟩ := g
  obtain ⟨d,m,q⟩ := attain (j G i n u.1)
  have win : Picks (Path E G) w d := ⟨l,m,q⟩
  by_cases b' : E.fresh d
  · have old : Picks (Path E H) w d := ⟨l,m,Prune.freshWins k r s b' (by omega) q⟩
    exact (e (Prune.uniquePick old p ▸ b')).elim
  obtain ⟨v',_,a',_,_,y'⟩ := Prune.ascend r b' win
  cases Prune.viaUnique k s a a'
  exact (Prune.uniquePick y' ⟨b.1,n,u⟩) ▸ win


theorem preserve (k : Prune.Narrow E 1)
    (s : Separate (members w) (menu w true) E)
    (r : Separate (members w) (menu w false) E)
    (z : ∀ v, Prune.Via (members w) E u v → 0<v.length → ¬Ratio v w) :
    ∀ i, Picks (Path E (menu w true)) u i ↔ Picks (Path E (menu w false)) u i := by
  intro i
  have e : ∀ v, Prune.Via (members w) E u v → Over (members w) v → 2≤v.length →
      (Picks (menu w true) v i ↔ Picks (menu w false) v i) :=
    fun _ p o l => and_congr Iff.rfl
      (exists_congr (HistoryCover.off (fun _ t => o _ t) (z _ p (by omega)) i))
  exact ⟨liftPick k s r (fun _ p o l => (e _ p o l).mp),
    liftPick k r s (fun _ p o l => (e _ p o l).mpr)⟩

theorem hidden (m : CoprimeCount w) (t : Dense w) (l : d<w.length)
    (b : ¬w.length ∣ u.length) :
    Limited d 1 (members w) (menu w true) (menu w false) u := by
  intro E _ s r k f F _ o
  have eq : maxima (Path E (menu w true)) (u.map F)=
      maxima (Path E (menu w false)) (u.map F) := by
    apply maximaEq o
    intro x y _ a _
    exact ⟨Leaves.pass s (fun x y u v => (reaches w x y u v).mp) a,
      Leaves.pass r (fun x y u v => (reaches w x y u v).mpr) a⟩
  refine ⟨eq,preserve k s r ?_,?_⟩
  · intro v p _ q
    apply b
    simpa [size p] using divides m q
  rw [← eq]
  exact preserve k s r fun _ p a => avoid m t l (HistoryCover.unit ..) o p a f

#print axioms liftPick
#print axioms preserve
#print axioms hidden
end HistorySharp
end Envelope
