import ProfileAdd
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Rect
open Linear
variable {Y : Type} {vs ws : List (Mask Y)} {bs : List (Mask X × Mask Y)}

theorem equal {s t : Mask X} {u v : Mask Y} (a : live s) (b : live u)
    (e : rect (s,u)=rect (t,v)) : s=t ∧ u=v := by
  obtain ⟨x,f⟩ := a
  obtain ⟨y,g⟩ := b
  have r (i j) : (s i ∧ u j) ↔ (t i ∧ v j) := Iff.of_eq (congrFun e (i,j))
  obtain ⟨k,l⟩ := (r x y).mp ⟨f,g⟩
  exact ⟨funext fun i => propext (by simpa [g,l] using r i y),
    funext fun j => propext (by simpa [f,k] using r x j)⟩

theorem inject (p : us.Nodup) (q : ws.Nodup) (a : ∀ t∈us, live t)
    (b : ∀ u∈ws, live u) : (cross us ws).Nodup := by
  induction us with
  | nil => simp [cross]
  | cons t us ih =>
    obtain ⟨n,d⟩ := List.nodup_cons.mp p
    have r := a t (by simp)
    change ((ws.map (fun u => rect (t,u)))++cross us ws).Nodup
    refine List.nodup_append.mpr ⟨?_,ih d (fun _ m => a _ (by simp [m])),?_⟩
    · clear ih
      induction ws with
      | nil => simp
      | cons u ws ih =>
        obtain ⟨g,k⟩ := List.nodup_cons.mp q
        rw [List.map_cons,List.nodup_cons]
        refine ⟨?_,ih k (fun _ m => b _ (by simp [m]))⟩
        intro e
        obtain ⟨v,m,l⟩ := List.mem_map.mp e
        exact g ((equal r (b v (by simp [m])) l).2 ▸ m)
    intro x m y l e
    obtain ⟨v,f,rfl⟩ := List.mem_map.mp m
    obtain ⟨s,h,u,_,rfl⟩ := membership.mp l
    exact n ((equal r (b _ f) e).1.symm ▸ h)

theorem crossReps (p : reps ts us) (q : reps vs ws) : reps (cross ts vs) (cross us ws) := by
  refine ⟨inject p.1 q.1 (fun i m => ((p.2 i).mp m).2) (fun i m => ((q.2 i).mp m).2),?_⟩
  intro t
  constructor
  · intro m
    obtain ⟨s,a,u,b,rfl⟩ := membership.mp m
    obtain ⟨l,x,f⟩ := (p.2 _).mp a
    obtain ⟨r,y,g⟩ := (q.2 _).mp b
    exact ⟨membership.mpr ⟨_,l,_,r,rfl⟩,(x,y),f,g⟩
  rintro ⟨m,z,a⟩
  obtain ⟨s,l,u,r,rfl⟩ := membership.mp m
  exact membership.mpr ⟨_,(p.2 _).mpr ⟨l,_,a.1⟩,_,(q.2 _).mpr ⟨r,_,a.2⟩,rfl⟩

theorem principalCross (a : principal ts) (b : principal vs) : principal (cross ts vs) := by
  rintro t m ⟨z,h⟩
  obtain ⟨s,l,u,r,rfl⟩ := membership.mp m
  obtain ⟨x,f,j⟩ := a s l ⟨_,h.1⟩
  obtain ⟨y,g,k⟩ := b u r ⟨_,h.2⟩
  refine ⟨(x,y),⟨f,g⟩,?_⟩
  intro v d e
  obtain ⟨i,n,w,o,rfl⟩ := membership.mp d
  exact fun _ p => ⟨j _ n e.1 _ p.1,k _ o e.2 _ p.2⟩

theorem multiplies (a : principal ts) (b : principal vs)
    (p : reps ts us) (q : reps vs ws) (k : Nat) :
    (∃ fs, decodes (cross ts vs) fs ∧ fs.length≤k) ↔ us.length*ws.length≤k := by
  rw [width (principalCross a b) (crossReps p q),lengthCross]

#print axioms multiplies
end Rect
end Profiles
end Shared
