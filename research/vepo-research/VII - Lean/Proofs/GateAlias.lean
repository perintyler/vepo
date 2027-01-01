import GateClass
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

open EmitGraph KeepTrial
variable {h B U : Nat} {r : Bool} {ws : List Word}

def detour : Edges := [(1,0),(2,3),(3,0)]

theorem routes (u : x∈[1,2]) (p : Walk detour x c n) :
    (x=c ∧ n=0) ∨ (x=1 ∧ c=0 ∧ n=1) ∨ (x=2 ∧ c=3 ∧ n=1) ∨
      (x=2 ∧ c=0 ∧ n=2) := by
  simp at u
  induction p with
  | start => exact .inl ⟨rfl,rfl⟩
  | step _ e ih =>
    simp [detour] at e
    omega

theorem common (o : Over (visible [1,2]) w) :
    ∃ n, Sum (expose [1,2] detour) w 0 n := by
  induction w with
  | nil => exact ⟨0,rfl⟩
  | cons x w ih =>
    obtain ⟨n,s⟩ := ih (fun y m => o _ (List.mem_cons_of_mem _ m))
    have v := o x List.mem_cons_self
    simp [visible] at v
    rcases v with rfl|rfl
    · exact ⟨1+n,1,n,⟨by decide,.step .start (by decide)⟩,s,rfl⟩
    exact ⟨2+n,2,n,⟨by decide,.step (y:=3) (.step .start (by decide)) (by decide)⟩,s,rfl⟩

theorem pivot (o : Over (visible [1,2]) w) (p : Mixed w) :
    ∃ n, Best (expose [1,2] detour) w 0 n := by
  obtain ⟨_,t⟩ := common o
  obtain ⟨d,n,g⟩ := attain t
  obtain ⟨x,u,y,v,r⟩ := p
  obtain ⟨_,⟨a,l⟩,_⟩ := entry g.1 u
  obtain ⟨_,⟨b,k⟩,_⟩ := entry g.1 v
  have f := routes a l
  have j := routes b k
  simp at a b
  have : d=0 := by omega
  subst d
  exact ⟨n,g⟩

theorem alias (o : Over (visible [1,2]) w) :
    Picks (expose [1,2] detour) w c ↔ Picks (row (visible [1,2]) 4 0) w c := by
  apply and_congr_right
  intro t
  by_cases p : Mixed w
  · obtain ⟨m,a⟩ := pivot o p
    have b := modelWins (show ¬visible [1,2] 0 by simp [visible]) (show 0<4 by decide) o p
    constructor
    · rintro ⟨n,h⟩
      rw [(unique h a).1]
      exact ⟨_,b⟩
    rintro ⟨n,h⟩
    rw [(unique h b).1]
    exact ⟨_,a⟩
  have v := List.getElem_mem (l:=w) (n:=0) (by omega)
  exact exists_congr fun _ => equalAt (constant unit o p v) (constant rowUnit o p v) _ _

theorem different : ¬InClass [1,2] 4 0 detour := by
  have s : ForkLoss.Domain [1,2] 4 0 2 :=
    ⟨by decide,⟨1,2,by simp [visible],by simp [visible],by decide⟩,by simp [Below,visible],
      by decide,by decide,by decide⟩
  intro a
  have b := (ForkLoss.member s).mp a
  have o : Over (visible [1,2]) [1,2] := fun _ h => h
  have win := (b [1,2] o (by decide) _ _).mpr
    (modelWins s.invisible s.pos o ⟨1,by decide,2,by decide,by decide⟩)
  have p := (ones unit o s.invisible win.1).2 rfl 2 (by decide)
  have := routes p.1 p.2
  omega

#print axioms alias
#print axioms different
end ForkGate
end Envelope
