import RankedChain
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Prune Attached Routed
variable {H : Row}

theorem arrive (h : Bound I H B) (ia : I a) (ib : I b) (u : B≤T) (o : c<B) :
    Path (bridge a b T k) H (T+k+3) c n ↔
      (∃ r, H b c r ∧ n=r+2) ∨ (∃ r, H a c r ∧ n=r+k+2) := by
  have l : Late B (bridge a b T k) := fun _ v => Nat.le_trans u v.1
  have f : (bridge a b T k).fresh (T+k+3) := by simp [bridge];omega
  have y : (bridge a b T k).fresh (T+1) := by simp [bridge];omega
  have s : (bridge a b T k).parents (T+1)=[b] := by simp [bridge];omega
  rw [enter h l f o,show (bridge a b T k).parents (T+k+3)=[T+1,T+k+2] by simp [bridge]]
  constructor
  · rintro ⟨x,m,d,p,rfl⟩
    simp at m
    rcases m with rfl|rfl
    · obtain ⟨r,t,v⟩ := (one h l y o s ib).mp p
      exact .inl ⟨r,t,by omega⟩
    obtain ⟨r,t,v⟩ := (chain h ia u o (Nat.le_refl k)).mp p
    exact .inr ⟨r,t,by omega⟩
  rintro (⟨r,t,v⟩|⟨r,t,v⟩)
  · exact ⟨T+1,by simp,r+1,(one h l y o s ib).mpr ⟨r,t,rfl⟩,by omega⟩
  exact ⟨T+k+2,by simp,r+k+1,(chain h ia u o (Nat.le_refl k)).mpr ⟨r,t,rfl⟩,by omega⟩

theorem scores (h : Bound I H B) (ia : I a) (ib : I b) (u : B≤T) (o : c<B) :
    Sum (Path (bridge a b T k) H) (tipsAt T k) c n ↔
      ∃ r, H a c r ∧ ((∃ s, H b c s ∧ n=r+s+3) ∨ (∃ s, H a c s ∧ n=r+s+k+3)) := by
  have l : Late B (bridge a b T k) := fun _ v => Nat.le_trans u v.1
  have f : (bridge a b T k).fresh T := by simp [bridge];omega
  have w : (bridge a b T k).parents T=[a] := by simp [bridge];omega
  constructor
  · rintro ⟨_,_,p,⟨_,v,t,d,rfl⟩,rfl⟩
    have : v=0 := d
    obtain ⟨r,q,g⟩ := (one h l f o w ia).mp p
    refine ⟨r,q,?_⟩
    rcases (arrive h ia ib u o).mp t with ⟨s,m,e⟩|⟨s,m,e⟩
    · exact .inl ⟨s,m,by omega⟩
    exact .inr ⟨s,m,by omega⟩
  rintro ⟨r,q,y⟩
  have first := (one (n:=r+1) h l f o w ia).mpr ⟨r,q,rfl⟩
  rcases y with ⟨s,m,e⟩|⟨s,m,e⟩
  · exact ⟨r+1,s+2,first,⟨s+2,0,(arrive h ia ib u o).mpr (.inl ⟨s,m,rfl⟩),rfl,rfl⟩,by omega⟩
  exact ⟨r+1,s+k+2,first,⟨s+k+2,0,(arrive h ia ib u o).mpr (.inr ⟨s,m,rfl⟩),rfl,rfl⟩,by omega⟩

#print axioms scores
end RankedFork
end Envelope
