import RankedList
import SearchTree
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Transcript
variable {ys zs : Word}

def Interleaved (I : Nat → Prop) (xs : Word) :=
  xs.Pairwise (fun x y => ∃ t, I t ∧ x<t ∧ t≤y)

theorem distinct (a : Interleaved I xs) : xs.Nodup := by
  apply List.nodup_iff_pairwise_ne.mpr
  exact List.Pairwise.imp (fun ⟨_,_,_,_⟩ => by omega) a

theorem boundary (a : Interleaved I (ys++zs)) (u : ys≠[]) (v : zs≠[]) :
    ∃ t, I t ∧ (∀ i∈ys, i<t) ∧ (∀ i∈zs, t≤i) := by
  obtain ⟨j,ws,rfl⟩ := List.exists_cons_of_ne_nil v
  obtain ⟨l,r,p⟩ := List.pairwise_append.mp a
  obtain ⟨t,g,b,d⟩ := p _ (List.getLast_mem u) j List.mem_cons_self
  refine ⟨t,g,?_,?_⟩
  · intro i m
    have e := List.dropLast_concat_getLast u
    have w := List.pairwise_append.mp (e.symm ▸ l :
      (ys.dropLast++[ys.getLast u]).Pairwise (fun x y => ∃ t, I t ∧ x<t ∧ t≤y))
    have x : i∈ys.dropLast++[ys.getLast u] := by rw [e];exact m
    rcases List.mem_append.mp x with y|z
    · obtain ⟨_,_,_,_⟩ := w.2.2 _ y _ List.mem_cons_self
      omega
    rw [List.mem_singleton.mp z]
    exact b
  intro i m
  rcases List.mem_cons.mp m with rfl|z
  · exact d
  obtain ⟨_,_,_,_⟩ := (List.pairwise_cons.mp r).1 _ z
  omega

theorem halve (a : Interleaved I xs) (l : 2≤xs.length) (b : xs.length≤2*k) :
    ∃ ys zs t, xs=ys++zs ∧ Interleaved I ys ∧ Interleaved I zs ∧
      ys.length≤k ∧ zs.length≤k ∧ I t ∧ (∀ i∈ys, i<t) ∧ (∀ i∈zs, t≤i) := by
  let m := xs.length/2
  have p : Interleaved I (xs.take m++xs.drop m) := by rw [List.take_append_drop];exact a
  have u := List.length_take (i:=m) (l:=xs)
  have v := List.length_drop (i:=m) (l:=xs)
  unfold m at *
  obtain ⟨t,g,s,z⟩ := boundary p (List.length_pos_iff.mp (by omega)) (List.length_pos_iff.mp (by omega))
  have w := List.pairwise_append.mp p
  exact ⟨_,_,t,(List.take_append_drop _ _).symm,w.1,w.2.1,by omega,by omega,g,s,z⟩

theorem information (d : xs.Nodup) {α : Type} {f : Nat → α → Bool}
    (w : ForkTests.Possible xs f e k) : xs.length≤2^(k-e) := by
  obtain ⟨t,v⟩ := w
  have u : xs ⊆ Comparator.Search.outcomes (k-e) (Retry.burn e t) := by
    intro i m
    obtain ⟨g,b⟩ := Retry.first (v i m)
    exact g ▸ Comparator.Search.reaches _ _ b
  exact Nat.le_trans (d.length_le_of_subset u) (Comparator.Search.capacity _ _)

#print axioms halve
#print axioms information
end RankedFork
end Envelope
