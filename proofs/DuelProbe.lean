import DuelSearch
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

structure Example where
  label : Nat
  start : Nat
  tail : Word
  limit : Nat
  deriving Repr

def build (T : Table) (i : Nat) (w : Word) : Example :=
  ⟨i,w.headD 0,w.tail,total T w i⟩

def tree (I : Nat → Prop) (B : Nat) (e : Example) :=
  probe I B e.limit e.start

def query (B : Nat) (e : Example) := test B e.limit e.tail

def Distinguishes (I : Nat → Prop) (B : Nat) (H G : Row) (e : Example) :=
  let E := tree I B e
  Legal I E ∧ Separate I H E ∧ Separate I G E ∧
    Prune.Narrow E 2 ∧ Over E.fresh (query B e) ∧
    Picks (Path E H) (query B e) e.label ∧ ¬ Picks (Path E G) (query B e) e.label

theorem charge (h : Valid H I T) (o : Over I w)
    (l : 2 ≤ w.length) (p : Best H w i n) : total T w i = n := by
  have t : Picks H w i := ⟨l,n,p⟩
  have m : Residual.Live H I w i := ⟨[],by simp [Over],by simpa using t⟩
  exact (totalLaw h o m).trans (unique (Residual.rawCost t) p).2

theorem exhibit (h : Valid H I T) (r : Bound I H B) (s : Bound I G B)
    (o : Over I w) (p : Picks (joint H G) w (2*i+1)) :
    Distinguishes I B H G (build T i w) := by
  obtain ⟨l,n,k⟩ := p
  obtain ⟨f,t⟩ := strict.mp k
  have e := charge h o l f
  cases w with
  | nil => simp at l
  | cons x w =>
    have a := o x (by simp)
    have d : Over I w := fun y m => o y (List.mem_cons_of_mem x m)
    have z : w ≠ [] := by intro eq;subst w;simp at l
    obtain ⟨_,q⟩ := common f.1 x (by simp)
    have b := (r.row _ _ _ q).2
    simp only [Distinguishes,tree,query,build,List.headD_cons,List.tail_cons,e]
    refine ⟨lawful r a,apart r,apart s,Leaves.thinProbe (by decide),?_,
      (threshold r a d z b).mpr ⟨n,f,Nat.le_refl _⟩,?_⟩
    · intro j m
      simp only [test,List.mem_cons,List.mem_map] at m
      rcases m with rfl|⟨y,my,rfl⟩
      · exact .inl (by omega)
      exact .inr ⟨y,d y my,rfl⟩
    intro g
    obtain ⟨m,c,le⟩ := (threshold s a d z b).mp g
    exact t i m c.1 (by unfold Before;omega)

#print axioms exhibit
end Duel
end Envelope
