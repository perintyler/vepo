import SuffixRealize
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {c : Letter} {vs : List Nat} {n : Nat}

theorem duplicate (p : c∈t) : ¬∃ w,
    table (c::t) w=1::table t [] := by
  rintro ⟨w,h⟩
  have f := tails h
  rw [runTable,cells,runTable,← runTable w t,f] at h
  have u := (List.cons.inj h).1
  have e := congrArg (fun l : List Nat => l.headD 0) f
  simp only [runTable,front,show score [] t=0 from rfl] at e
  have b : c∈w := Classical.byContradiction (fun q => by rw [noLetter q,e] at u; contradiction)
  have o := bound w t [c] ⟨List.singleton_sublist.mpr b,List.singleton_sublist.mpr p⟩
  rw [e] at o
  contradiction

theorem allLaw : (∀ vs∈profiles t.length, ∃ w, table t w=vs) ↔ t.Nodup := by
  constructor
  · induction t with
    | nil => simp
    | cons c t ih =>
      intro h
      rw [List.nodup_cons]
      constructor
      · intro a
        apply duplicate a
        apply h
        rw [List.length_cons,profiles]
        refine List.mem_flatMap.mpr ⟨_,fits [] t,?_⟩
        have g : (table t []).headD 0=0 := by rw [runTable,front]; rfl
        rw [choices,g]; simp
      apply ih
      intro vs r
      obtain ⟨w,g⟩ := h (vs.headD 0::vs) (List.mem_flatMap.mpr ⟨_,r,List.mem_cons_self⟩)
      exact ⟨w,tails g⟩
  intro h vs r
  obtain ⟨w,_,e⟩ := realize h r
  exact ⟨w,e⟩

def drops : Word → List Nat → Word
  | a::as, k::ks => if ks.headD 0<k then a::drops as ks else drops as ks
  | _,_ => []

theorem dropsFail :
    let t : Word := [none,none,some 0]
    let v := table t [some 0,none,none]
    v=[2,1,1,0] ∧ table t (drops t v)=[2,2,1,0] := by decide

#print axioms allLaw
#print axioms dropsFail
end Residual
end Alignment
end CutModel
