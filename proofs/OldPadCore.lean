import ManyReject
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

def rail (A : Word) (b : Nat) : Extension where
  fresh i := i∈A
  parents i := [HistoryLine.parent b i A]

theorem linked (n : A.Nodup) : Linked (rail A b) b A :=
  HistoryLine.build n (fun _ p => ⟨p,rfl⟩)

theorem legal (n : A.Nodup) (p : I b) (z : b∉A) : Legal I (rail A b) := by
  refine ⟨⟨A.sum+1,fun _ t => Nat.lt_succ_of_le (HistoryShape.limit t)⟩,
    fun x => A.reverse.idxOf x,?_⟩
  intro i t j q
  have a := readyChain (b:=b) n (linked n) (by simp : b∈[b])
    (fun i y => by simp;intro e; exact z (e ▸ y))
  rcases earlier a (List.mem_reverse.mpr t) q with h|⟨l,r⟩
  · exact .inl (List.mem_singleton.mp h ▸ p)
  exact .inr ⟨List.mem_reverse.mp l,r⟩

theorem late (i : Nat) (t : i∈List.range' B d) : B≤i := by
  obtain ⟨_,_,rfl⟩ := List.mem_range'.mp t
  omega

theorem arrange (h : Bound I H B) (o : Over I w) (l : width w≤width u) :
    let A := List.range' B (width u-width w)
    ∃ f, Named u f ∧ (u.map f).eraseDups=A++w.eraseDups := by
  let A := List.range' B (width u-width w)
  have n : (A++w.eraseDups).Nodup := by
    refine List.nodup_append.mpr ⟨List.nodup_range' ..,Arms.distinct _,?_⟩
    intro x p y q
    have := h.visible _ (o _ (List.mem_eraseDups.mp q))
    have := late _ p
    omega
  have e : u.eraseDups.length=(A++w.eraseDups).length := by
    rw [List.length_append,List.length_range']
    unfold width at *
    omega
  obtain ⟨f,q⟩ := HistoryPadding.place (Arms.distinct _) e
  have a : Named u.eraseDups f := HistoryIso.injective (v:=A++w.eraseDups)
    (by rwa [nodupWidth n,nodupWidth (Arms.distinct _)]) (by rw [q];exact List.Subset.refl _)
  have b : Named u f := fun _ x _ y => a _ (List.mem_eraseDups.mpr x) _ (List.mem_eraseDups.mpr y)
  exact ⟨f,b,(HistoryShape.ordered b).trans q⟩

#print axioms linked
#print axioms legal
#print axioms late
#print axioms arrange
end HistoryOldPadding
end Envelope
