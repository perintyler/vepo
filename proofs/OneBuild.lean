import OneRule
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def src (T x : Nat) := T+4+2*x
def skipID (T x : Nat) := T+5+2*x
def tips (ids w : Word) (T : Nat) := ids.map (src T) ++ w.map (skipID T)
def nodes (ids w : Word) (T : Nat) := [T,T+1,T+2,T+3] ++ tips ids w T

def build (ids w : Word) (T : Nat) : Extension where
  fresh x := x∈nodes ids w T
  parents x :=
    if x=T then [] else if x≤T+2 then [T] else if x=T+3 then ids else
    let n := x-(T+4)
    if n%2=0 then [n/2,T+1,T+3] else (T+2)::ids.filter (fun y => y≠n/2)

theorem parts : (build ids w T).fresh x ↔
    x=T ∨ x=T+1 ∨ x=T+2 ∨ x=T+3 ∨
      (∃ y∈ids, src T y=x) ∨ (∃ y∈w, skipID T y=x) := by
  simp [build,nodes,tips]

theorem late : Late T (build ids w T) := by
  intro x e
  rcases parts.mp e with e|e|e|e|⟨_,_,rfl⟩|⟨_,_,rfl⟩ <;> first | omega | (simp only [src,skipID];omega)

theorem source : (build ids w T).parents (src T x)=[x,T+1,T+3] := by
  have a : src T x-(T+4)=2*x := by unfold src;omega
  simp [build,a,show src T x≠T by unfold src;omega,
    show ¬src T x≤T+2 by unfold src;omega,show src T x≠T+3 by unfold src;omega]

theorem missing : (build ids w T).parents (skipID T x)=
    (T+2)::ids.filter (fun y => y≠x) := by
  have a : (skipID T x-(T+4))%2=1 := by unfold skipID;omega
  have b : (skipID T x-(T+4))/2=x := by unfold skipID;omega
  simp [build,a,b,show skipID T x≠T by unfold skipID;omega,
    show ¬skipID T x≤T+2 by unfold skipID;omega,show skipID T x≠T+3 by unfold skipID;omega]

theorem legal : Legal (visible ids) (build ids w T) := by
  refine ⟨⟨(0::nodes ids w T).max (by simp)+1,fun x e =>
    Nat.lt_succ_of_le (List.le_max_of_mem (List.mem_cons_of_mem _ e))⟩,id,?_⟩
  intro x f y e
  have low : ∀ z, T≤z → z≤T+3 → (build ids w T).fresh z :=
    fun _ _ _ => parts.mpr (by omega)
  rcases parts.mp f with rfl|rfl|rfl|rfl|⟨z,a,rfl⟩|⟨z,_,rfl⟩
  · simp [build] at e
  · simp [build] at e
    exact .inr ⟨low _ (by omega) (by omega),by simp;omega⟩
  · simp [build] at e
    exact .inr ⟨low _ (by omega) (by omega),by simp;omega⟩
  · exact .inl (by simpa [build,visible] using e)
  · rw [source] at e
    simp at e
    by_cases p : y=z
    · exact .inl (p ▸ a)
    exact .inr ⟨low _ (by omega) (by omega),by simp [src];omega⟩
  rw [missing] at e
  rcases List.mem_cons.mp e with rfl|h
  · exact .inr ⟨low _ (by omega) (by omega),by simp [skipID];omega⟩
  exact .inl (List.mem_filter.mp h).1

#print axioms legal
end ForkOne
end Envelope
