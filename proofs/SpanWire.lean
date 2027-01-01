import SpanGap
namespace Envelope
namespace HistorySpan
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

def size (k r : Nat) := 2*k+1+2*r

theorem fitsWire (j : Face w v) :
    Fits (2*k+1+width w) (wire v v B k a F D).fresh := by
  refine ⟨List.range' B (2*k+1) ++ w.eraseDups.map (tip B k),by simp [width],?_⟩
  rintro x (⟨b,c⟩|⟨i,p,rfl⟩)
  · exact List.mem_append.mpr (.inl (List.mem_range'.mpr ⟨x-B,by omega,by omega⟩))
  exact List.mem_append.mpr (.inr (List.mem_map_of_mem (List.mem_eraseDups.mpr
    (HistoryShape.subset j p))))

theorem budgeted (l : Fits i E.fresh) (r : Fits j U.fresh) (t : i+j≤d) :
    Fits d (combine E U).fresh := by
  obtain ⟨v,n,b⟩ := l
  obtain ⟨u,m,c⟩ := r
  exact ⟨v++u,by rw [List.length_append];omega,
    fun x p => List.mem_append.mpr (Or.imp (b x) (c x) p)⟩

theorem after (t : Limited d 2 I H G w) (a : Legal I E) (h : Separate I H E)
    (g : Separate I G E) (p : Prune.Narrow E 2) (l : Fits i E.fresh) (z : i+width w≤d) :
    Limited (width w) 1 (Leaves.Vis I E) (Path E H) (Path E G) w := by
  intro U u b c e q f r o
  have y : Over (Leaves.Vis I (combine E U)) (w.map f) := by
    intro x v
    rcases o x v with (s|s)|s
    · exact .inl s
    · exact .inr (.inl s)
    exact .inr (.inr s)
  have x := t _ (HistoryJoin.legal a u b) (HistoryJoin.sep h b) (HistoryJoin.sep g c)
    (HistoryJoin.narrow b p (fun i j => Nat.le_trans (e i j) (by decide)))
    (budgeted l q z) f r y
  rwa [HistoryJoin.paths a b,HistoryJoin.paths a c] at x

#print axioms fitsWire
#print axioms budgeted
#print axioms after
end HistorySpan
end Envelope
