import ProfileLeast
namespace Shared
namespace Profiles
namespace Rect
open Linear
variable {X Y : Type} {ts us : List (Mask X)} {vs ws : List (Mask Y)}
variable {t : Mask X} {u : Mask Y} {r : Mask (X × Y)}

def joinAxes (us : List (Mask X)) (ws : List (Mask Y)) :=
  us.map (fun t => left t Y) ++ ws.map (right X)

def basis (ts us : List (Mask X)) :=
  truth X∈ts ∧ bare ts ∧ least ts (allOf us) ∧ us.Nodup

theorem bareProduct (p : bare ts) (q : bare vs) : bare (cross ts vs) := by
  obtain ⟨x,f⟩ := p
  obtain ⟨y,g⟩ := q
  refine ⟨(x,y),?_⟩
  intro r m h
  obtain ⟨t,i,u,j,rfl⟩ := membership.mp m
  rw [f t i h.1,g u j h.2]
  funext z
  simp [rect,truth]

theorem truthCross (a : truth X∈ts) (b : truth Y∈vs) : truth (X × Y)∈cross ts vs :=
  membership.mpr ⟨_,a,_,b,by funext z;simp [rect,truth]⟩

theorem basisProduct (p : basis ts us) (q : basis vs ws) :
    basis (cross ts vs) (joinAxes us ws) := by
  obtain ⟨a,d,h,m⟩ := p
  obtain ⟨b,e,g,n⟩ := q
  have x : Nonempty X := d.elim (fun x _ => ⟨x⟩)
  have y : Nonempty Y := e.elim (fun y _ => ⟨y⟩)
  have l (t) : t∈us ↔ forcedSet ts t := by
    change allOf us t ↔ _
    rw [(leastLaw.mp h).1]
  have r (u) : u∈ws ↔ forcedSet vs u := by
    change allOf ws u ↔ _
    rw [(leastLaw.mp g).1]
  refine ⟨truthCross a b,bareProduct d e,leastLaw.mpr ⟨?_,?_⟩,?_⟩
  · funext v
    apply propext
    simp [allOf,joinAxes,axesOnly a b,l,r,d,e]
  · exact criterion.mp ((productLeast a b).mpr
      ⟨Or.inr ⟨⟨_,h⟩,e⟩,Or.inr ⟨⟨_,g⟩,d⟩⟩)
  obtain ⟨i⟩ := x
  obtain ⟨j⟩ := y
  have liveL (t) (k : t∈us) : live t := by
    obtain ⟨_,z,_,w,_⟩ := (l t).mp k
    exact ⟨z,w⟩
  refine List.nodup_append.mpr ⟨List.pairwise_map.mpr ?_,List.pairwise_map.mpr ?_,?_⟩
  · exact List.Pairwise.imp_of_mem (fun {s t} k _ v f =>
      v (equal (liveL s k) ⟨j,trivial⟩ f).1) m
  · apply List.Pairwise.imp_of_mem _ n
    intro u v k _ w f
    obtain ⟨_,z,_,c,_⟩ := (r u).mp k
    exact w (equal ⟨i,trivial⟩ ⟨z,c⟩ f).2
  intro s k t o f
  obtain ⟨u,w,rfl⟩ := List.mem_map.mp k
  obtain ⟨v,_,rfl⟩ := List.mem_map.mp o
  exact active ((l u).mp w) (equal (liveL u w) ⟨j,trivial⟩ f).1

theorem fixed (h : basis ts us) (k : Nat) :
    (∃ bs, bs ⊆ ts ∧ identifies ts (allOf bs) ∧ bs.length≤k) ↔ us.length≤k := by
  obtain ⟨_,_,⟨a,b,c⟩,d⟩ := h
  constructor
  · rintro ⟨bs,m,p,l⟩
    exact Nat.le_trans (d.length_le_of_subset
      (show us ⊆ bs from fun {_} n => c _ (fun _ r => m r) p _ n)) l
  exact fun l => ⟨us,fun {_} n => a _ n,b,l⟩

#print axioms basisProduct
#print axioms fixed
end Rect
end Profiles
end Shared
