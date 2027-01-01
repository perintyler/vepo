from lattice import checkpoint
z=checkpoint([[0,0,0],[0,0]],[(0,1,1,1),(1,1,0,2)])
print(z.domains,z.least,z.greatest,z.optimal([1,0]),z.optimal([1,1]))
