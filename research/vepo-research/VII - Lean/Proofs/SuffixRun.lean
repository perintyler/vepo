import SuffixTrace
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {A : Type} [DecidableEq A]

variable (f : Site → Bool → A → A) (nil : A)

def fold : List Site → Bits → A
  | [], _ => nil
  | s::ss, x => f s (x s.i) (fold ss x)

omit [DecidableEq A] in
theorem changeBits {ss : List Site} {x y : Bits} (h : ∀ i∈ss.map Site.i, x i=y i) :
    fold f nil ss x=fold f nil ss y := by
  induction ss with
  | nil => rfl
  | cons s ss ih =>
    rw [fold,fold,h s.i (by simp),ih (fun i m => h i (by simp [m]))]

theorem changeTrace {ss : List Site} {x y : Bits} (before : List Nat)
    (h : ∀ i∈ss.map Site.i, x i=y i) : trace before ss x=trace before ss y := by
  apply List.map_congr_left
  intro i m
  rw [h i (List.mem_filter.mp m).1]

def advance (before : List Nat) (s : Site) (v : Memory × A) :=
  ([false,true].filter (fun b => consistent s.i b v.1)).map
    (fun b => (keep before ((s.i,b)::v.1), f s b v.2))

def run : List Nat → List Site → List (Memory × A)
  | _, [] => [([],nil)]
  | before, s::ss =>
      ((run (s.i::before) ss).flatMap (advance f before s)).eraseDups

theorem reachable (ss : List Site) (before : List Nat) (v : Memory × A) :
    v∈run f nil before ss ↔ ∃ x, v=(trace before ss x,fold f nil ss x) := by
  induction ss generalizing before v with
  | nil =>
    simp only [run,List.mem_singleton,trace,List.map_nil,List.filter_nil,fold]
    exact ⟨fun h => ⟨fun _ => false,h⟩,fun ⟨_,h⟩ => h⟩
  | cons s ss ih =>
    rw [run,List.mem_eraseDups,List.mem_flatMap]
    constructor
    · rintro ⟨r,h,m⟩
      obtain ⟨x,rfl⟩ := (ih _ _).mp h
      obtain ⟨b,t,rfl⟩ := List.mem_map.mp m
      have d := (traceLaw s.i before ss x b).mp (List.mem_filter.mp t).2
      let y : Bits := fun k => if k=s.i then b else x k
      have c : ∀ k∈ss.map Site.i, x k=y k := by
        intro k a
        by_cases e : k=s.i
        · subst k
          simp [y,d a]
        simp [y,e]
      refine ⟨y,?_⟩
      simp only [changeTrace _ c,changeBits f nil c,fold,← traceStep,
        show y s.i=b by simp [y]]
    rintro ⟨x,rfl⟩
    refine ⟨_,(ih _ _).mpr ⟨x,rfl⟩,List.mem_map.mpr ⟨x s.i,?_,?_⟩⟩
    · exact List.mem_filter.mpr ⟨by cases x s.i <;> simp,
        (traceLaw ..).mpr (fun _ => rfl)⟩
    simp only [traceStep,fold]

#print axioms reachable
end Residual
end Alignment
end CutModel
