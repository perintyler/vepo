import RecordUnion
namespace CutModel
namespace Alignment
open Records

theorem reduce (t : Word) (ws : List Word) :
    ∃ r, r.Sublist t ∧ r.length≤(ws.map (score t)).sum ∧
      (ws.map (score t)).sum≤(ws.map List.length).sum ∧
      (∀ c∈r, ∃ w∈ws, c∈w) ∧
      ∀ w∈ws, score r w=score t w ∧ dist t w=dist r w+(t.length-r.length) := by
  induction ws with
  | nil => exact ⟨[],by simp⟩
  | cons w ws ih =>
    obtain ⟨u,h,n,l,m,q⟩ := ih
    obtain ⟨v,⟨a,b⟩,e⟩ := achieve t w
    obtain ⟨r,i,j,p,k,g⟩ := unite h a
    have best (y : Word) (d : y∈w::ws) : score r y=score t y := by
      apply Nat.le_antisymm (mono p y)
      rcases List.mem_cons.mp d with rfl|s
      · rw [← e]
        exact bound _ _ _ ⟨j,b⟩
      rw [← (q y s).1]
      exact mono i _
    have := b.length_le
    refine ⟨r,p,by simp only [List.map_cons,List.sum_cons];omega,
      by simp only [List.map_cons,List.sum_cons];omega,?_,?_⟩
    · intro c d
      rcases g _ d with y|z
      · obtain ⟨f,s,t⟩ := m _ y
        exact ⟨f,List.mem_cons_of_mem _ s,t⟩
      exact ⟨w,by simp,b.subset z⟩
    intro y d
    obtain ⟨z,⟨u,v⟩,f⟩ := achieve r y
    have c := p.length_le
    have s := u.length_le
    have t := v.length_le
    have o := best y d
    exact ⟨o,by unfold dist;omega⟩

def sources := [text false false,text false true,text true false,text true true]

theorem twenty (t : Word) :
    ∃ r, r.Sublist t ∧ r.length≤20 ∧ (∀ c∈r, ∃ w∈sources, c∈w) ∧
      ∀ x y, score r (text x y)=score t (text x y) ∧
        dist t (text x y)=dist r (text x y)+(t.length-r.length) := by
  obtain ⟨r,p,u,v,a,b⟩ := reduce t sources
  exact ⟨r,p,Nat.le_trans u v,a,fun x y => b _ (by cases x <;> cases y <;> decide)⟩

#print axioms twenty
end Alignment
end CutModel
