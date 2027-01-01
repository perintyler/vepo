import RecordImage
namespace CutModel
namespace Alignment
open Records

abbrev Code := Int × Int × Int

def rowPrice (t : Word) : Code :=
  let base : Int := dist t (text false false)
  ((dist t (text false true) : Int)-base,(dist t (text true false) : Int)-base,
   (dist t (text true true) : Int)-base)

def encode (c : Code) : Code :=
  (2-2*c.1,2-2*c.2.1,4-2*(c.1+c.2.1+c.2.2))

theorem distinctCodes : Function.Injective encode := by
  rintro ⟨g,h,d⟩ ⟨x,y,z⟩ e
  simp only [encode,Prod.mk.injEq] at *
  omega

theorem readCode (t : Word) (g h d : Int) :
    rowPrice t=encode (g,h,d) ↔ profile t g h d := by
  simp only [rowPrice,encode,profile,priceRule,Prod.mk.injEq,
    show (text false false).length=3 from rfl,show (text false true).length=5 from rfl,
    show (text true false).length=5 from rfl,show (text true true).length=7 from rfl]
  omega

theorem hasCode (t : Word) : ∃ g h d, profile t g h d := by
  let s : Int := score t (text false false)
  let g : Int := score t (text false true)-s
  let h : Int := score t (text true false)-s
  exact ⟨g,h,score t (text true true)-s-g-h,by simp only [profile,g,h,s];omega⟩

theorem complete (c : Code) : c∈codes.map encode ↔ ∃ t, rowPrice t=c := by
  rw [List.mem_map]
  constructor
  · rintro ⟨⟨g,h,d⟩,e,rfl⟩
    obtain ⟨t,p⟩ := (member ..).mp e
    exact ⟨t,(readCode ..).mpr p⟩
  rintro ⟨t,rfl⟩
  obtain ⟨g,h,d,e⟩ := hasCode t
  exact ⟨(g,h,d),(member ..).mpr ⟨t,e⟩,((readCode ..).mpr e).symm⟩

theorem priceCount : (codes.map encode).Nodup ∧ (codes.map encode).length=68 :=
  ⟨count.1.map encode (fun _ _ h => distinctCodes.ne h),by rw [List.length_map,count.2]⟩

theorem priceThreshold (n : Nat) :
    (∀ t, ∃ u, u.length≤n ∧ rowPrice u=rowPrice t) ↔ 8≤n := by
  rw [← threshold]
  constructor
  · intro e g h d p
    obtain ⟨t,q⟩ := (characterize ..).mpr p
    obtain ⟨u,b,c⟩ := e t
    exact ⟨u,b,(readCode ..).mp (c.trans ((readCode ..).mpr q))⟩
  intro e t
  obtain ⟨g,h,d,x⟩ := hasCode t
  obtain ⟨u,b,c⟩ := e g h d (bounds _ _ _ _ x)
  exact ⟨u,b,((readCode ..).mpr c).trans ((readCode ..).mpr x).symm⟩

#print axioms complete
#print axioms priceCount
#print axioms priceThreshold
end Alignment
end CutModel
