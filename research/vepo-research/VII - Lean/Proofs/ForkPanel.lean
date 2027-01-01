import ForkIsolate
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

abbrev ask := ForkClass.probe

def batch (x : Nat) (ids : Word) (k : Nat) :=
  ids.map (fun y => ask x y k) ++ (if k=2 then [] else ids.map (fun y => ask y x k))

def panel (k : Nat) : Word → List Word
  | [] => []
  | x::ids => batch x ids k ++ panel k ids

theorem inside : w∈batch x ids k ↔
    (∃ y∈ids, ask x y k=w) ∨ (k≠2 ∧ ∃ y∈ids, ask y x k=w) := by
  by_cases a : k=2 <;> simp [batch,a]

theorem typed (d : ids.Nodup) (e : w∈panel k ids) :
    ∃ x∈ids, ∃ y∈ids, x≠y ∧ ask x y k=w := by
  induction ids with
  | nil => simp [panel] at e
  | cons x ids ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp d
    rw [panel,List.mem_append,inside] at e
    rcases e with (⟨y,t,h⟩|⟨_,y,t,h⟩)|m
    · exact ⟨x,by simp,y,by simp [t],by grind,h⟩
    · exact ⟨y,by simp [t],x,by simp,by grind,h⟩
    obtain ⟨u,v,y,t,f,h⟩ := ih b m
    exact ⟨u,by simp [v],y,by simp [t],f,h⟩

theorem orientations (a : y∈ids) :
    (∃ w∈batch x ids k, w.Perm (ask x y k)) ∧
      ∃ w∈batch x ids k, w.Perm (ask y x k) := by
  have b := (inside (x:=x) (ids:=ids) (k:=k)).mpr (.inl ⟨y,a,rfl⟩)
  refine ⟨⟨_,b,.refl _⟩,?_⟩
  by_cases h : k=2
  · subst k
    exact ⟨_,b,.swap y x []⟩
  exact ⟨_,inside.mpr (.inr ⟨h,y,a,rfl⟩),.refl _⟩

theorem contains (a : x∈ids) (b : y∈ids) (d : x≠y) :
    ∃ w∈panel k ids, w.Perm (ask x y k) := by
  induction ids with
  | nil => contradiction
  | cons z ids ih =>
    rw [panel]
    rcases List.mem_cons.mp a with rfl|v
    · obtain ⟨w,m,u⟩ := (orientations (x:=x) (k:=k)
        ((List.mem_cons.mp b).resolve_left (Ne.symm d))).1
      exact ⟨w,List.mem_append_left _ m,u⟩
    rcases List.mem_cons.mp b with rfl|t
    · obtain ⟨w,m,u⟩ := (orientations (x:=y) (k:=k) v).2
      exact ⟨w,List.mem_append_left _ m,u⟩
    obtain ⟨w,m,u⟩ := ih v t
    exact ⟨w,List.mem_append_right _ m,u⟩

#print axioms typed
#print axioms contains
end ForkHorizon
end Envelope
