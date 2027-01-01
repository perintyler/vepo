import ForkShortest
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

def Across (ids : Word) (es : Edges) (n : Nat) :=
  ∃ x∈ids, ∃ y∈ids, x≠y ∧ Walk es x y n

def Interior (ids : Word) (es : Edges) (hs : Word) :=
  ∀ x∈ids, ∀ y∈ids, x≠y → ∀ z, z∉ids → ∀ a b,
    Walk es x z a → Walk es z y b → z∈hs

theorem join (p : Walk es x y a) (q : Walk es y z b) : Walk es x z (a+b) := by
  induction q with
  | start => exact p
  | step _ e ih => exact .step ih e

theorem along (p : WalkLayers.Short es x z a) (q : Walk es z y b) :
    ∃ v : Word, v.Nodup ∧ v.length=a ∧
      ∀ j∈v, j≠x ∧ ∃ m n, m≤a ∧ Walk es x j m ∧ Walk es j y n := by
  induction a generalizing z b with
  | zero => exact ⟨[],by simp⟩
  | succ a ih =>
    obtain ⟨j,u,e⟩ := WalkLayers.predecessor p
    obtain ⟨v,l,t,r⟩ := ih u (join (.step .start e) q)
    have d : z≠x := by
      rintro rfl
      have := p.2 _ .start
      omega
    have g : z∉v := by
      intro f
      obtain ⟨_,m,_,_,o,_⟩ := r _ f
      have := p.2 _ o
      omega
    refine ⟨z::v,List.nodup_cons.mpr ⟨g,l⟩,by simp [t],?_⟩
    intro c m
    rcases List.mem_cons.mp m with rfl|f
    · exact ⟨d,_,_,Nat.le_refl _,p.1,q⟩
    obtain ⟨d,_,_,t,o,s⟩ := r c f
    exact ⟨d,_,_,Nat.le.step t,o,s⟩

theorem crossing (g : Interior ids es hs) (u : Across ids es n) :
    ∃ m, Across ids es m ∧ m≤hs.length+1 := by
  obtain ⟨k,r,t⟩ := least (show ∃ k, Across ids es k from ⟨_,u⟩)
  refine ⟨k,r,?_⟩
  obtain ⟨x,l,y,f,d,p⟩ := r
  have a : WalkLayers.Short es x y k := ⟨p,fun _ q => t _ ⟨x,l,y,f,d,q⟩⟩
  cases k with
  | zero => omega
  | succ k =>
    obtain ⟨j,b,e⟩ := WalkLayers.predecessor a
    obtain ⟨v,i,o,w⟩ := along b (.step .start e)
    have z : v ⊆ hs := by
      intro c m
      obtain ⟨r,_,_,_,y1,y2⟩ := w c m
      apply g x l y f d c _ _ _ y1 y2
      intro u
      have := t _ ⟨x,l,c,u,Ne.symm r,y1⟩
      omega
    have := i.length_le_of_subset z
    omega

#print axioms along
#print axioms crossing
end ForkHorizon
end Envelope
