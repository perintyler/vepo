import RecordExtremes
namespace CutModel
namespace Alignment
open Records

def envelope (l a p b q r : Nat) :=
  min (min (a+p) (b+q)) (max (min (b+r) (p+l)) (min (q+r) (a+l)))

def advantage (t l a p w b q r : Word) : Int :=
  (score t ((l++a)++(w++(b++r))) : Int)+score t ((l++p)++(w++(q++r)))-
    score t ((l++a)++(w++(q++r)))-score t ((l++p)++(w++(b++r)))

theorem replace (t l u v r : Word) :
    score t (l++(u++r)) ≤ score t (l++(v++r))+u.length := by
  obtain ⟨s,d,rfl,e⟩ := splitCost t l (u++r)
  have := cap d u r
  have f := fit d u
  have g := more d (List.sublist_append_right v r)
  have h := join s d l (v++r)
  omega

theorem outerBound (t l a p w b q r : Word) :
    advantage t l a p w b q r ≤
      envelope l.length a.length p.length b.length q.length r.length := by
  have x := rectangle t w (l++a) (b++r) (l++p) (q++r)
  have i := replace t l a p (w++(b++r))
  have j := replace t l p a (w++(q++r))
  have u := replace t (l++a++w) b q r
  have v := replace t (l++p++w) q b r
  simp only [advantage,envelope,limit,List.length_append,List.append_assoc] at *
  omega

#print axioms outerBound
end Alignment
end CutModel
