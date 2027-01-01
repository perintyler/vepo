import PooledCross
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def tags (ids : Word) (T k : Nat) := ids++List.range' T (k-ids.length)
def fan (ids w : Word) (T : Nat) : Extension where
  fresh x := x∈w.map (T+·)
  parents x := ids.filter fun y => y≠x-T

theorem tagsLaw (d : ids.Nodup) (b : Below (visible ids) T) :
    ids⊆tags ids T k ∧ (tags ids T k).Nodup ∧
    (tags ids T k).length=max ids.length k := by
  refine ⟨fun _ m => List.mem_append_left _ m,?_,by simp [tags];omega⟩
  rw [tags,List.nodup_append]
  refine ⟨d,List.nodup_range' 1,?_⟩
  rintro x u y v rfl
  exact Nat.not_le_of_gt (b _ u) (List.mem_range'_1.mp v).1

theorem late : Late T (fan ids w T) := by
  intro x u
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp u
  omega

theorem legal : Legal (visible ids) (fan ids w T) := by
  refine ⟨⟨(0::w.map (T+·)).max (by simp)+1,?_⟩,id,fun _ _ _ p => .inl (List.mem_filter.mp p).1⟩
  intro x e
  exact Nat.lt_succ_of_le (List.le_max_of_mem (List.mem_cons_of_mem _ e))

theorem atTag (g : Bound (visible ids) H T) (p : x∈w) :
    Path (fan ids w T) H (T+x) c n ↔
    (c=T+x ∧ n=0) ∨ ∃ m, avoid ids H x c m ∧ n=m+1 := by
  have f : (fan ids w T).fresh (T+x) := List.mem_map.mpr ⟨_,p,rfl⟩
  rw [branch (sep g late) f]
  apply or_congr_right
  have e : (fan ids w T).parents (T+x)=ids.filter (fun y => y≠x) := by simp [fan]
  rw [e]
  constructor
  · rintro ⟨y,u,m,q,rfl⟩
    simp at u
    exact ⟨m,⟨y,u.1,u.2,(fromOld (sep g late) u.1).mp q⟩,rfl⟩
  rintro ⟨m,⟨y,u,d,r⟩,rfl⟩
  exact ⟨y,by simp [u,d],m,.old r,rfl⟩

#print axioms tagsLaw
#print axioms atTag
end ForkPool
end Envelope
