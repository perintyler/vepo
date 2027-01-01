import TableBoundary
namespace Occupancy
namespace BinaryMenu
abbrev Word := List Bool

def all : List Word → List Word
  | [] => [[]]
  | w::ws => (all ws).map (w++·) ++ (all ws).map (false::·)

def run (ws : List Word) (n : Nat) := (all ws).filter (fun w => w.length==n)
def Long (ws : List Word) (d : Nat) := ∀ w∈ws, w.length=d+1
variable {ws : List Word} {d : Nat}

theorem minimum (ws : List Word) (h : Long ws d) :
    ∀ y∈all ws, ws.length≤y.length := by
  induction ws with
  | nil => simp
  | cons w ws ih =>
    have u := h w (by simp)
    have t := ih (fun y m => h y (by simp [m]))
    intro y l
    rcases List.mem_append.mp l with e|e
    · obtain ⟨z,m,rfl⟩ := List.mem_map.mp e
      have := t z m
      simp; omega
    · obtain ⟨z,m,rfl⟩ := List.mem_map.mp e
      simpa using t z m

theorem baseline (z : 0<d) (h : Long ws d) :
    run ws ws.length=[List.replicate ws.length false] := by
  induction ws with
  | nil => rfl
  | cons w ws ih =>
    have l := h w (by simp)
    have t : Long ws d := fun y m => h y (by simp [m])
    have e : ((all ws).map (w++·)).filter (fun v => v.length==(w::ws).length)=[] := by
      apply List.eq_nil_iff_forall_not_mem.mpr
      intro u m
      obtain ⟨p,r⟩ := List.mem_filter.mp m
      obtain ⟨v,a,rfl⟩ := List.mem_map.mp p
      have := minimum ws t v a
      simp at r
      omega
    unfold run at *
    rw [all,List.filter_append,e,List.nil_append,List.filter_map]
    simp [Function.comp_def,ih t,List.replicate_succ]

theorem single {w : Word} (z : 0<d) (l : w.length=d+1) (h : Long ws d) :
    run (w::ws) ((w::ws).length+d)=
      (w++List.replicate ws.length false)::(run ws (ws.length+d)).map (false::·) := by
  have a := baseline z h
  unfold run at *
  rw [all,List.filter_append,List.filter_map,List.filter_map]
  have p : (fun y : Word => (w++y).length==(w::ws).length+d)=
      (fun y => y.length==ws.length) := by
    funext y; apply Bool.eq_iff_iff.mpr
    simp; omega
  have q : (fun y : Word => (false::y).length==(w::ws).length+d)=
      (fun y => y.length==ws.length+d) := by
    funext y; apply Bool.eq_iff_iff.mpr
    simp; omega
  simp only [Function.comp_def,p,q,a,List.map_cons,List.map_nil,List.singleton_append]
#print axioms single
end BinaryMenu
end Occupancy
