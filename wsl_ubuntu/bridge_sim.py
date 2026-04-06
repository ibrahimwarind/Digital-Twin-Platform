from fenics import *
import numpy as np

# 1. Mesh Create Karen (Bridge ki shape)
mesh = BoxMesh(Point(0, 0, 0), Point(10, 1, 1), 10, 3, 3)
V = VectorFunctionSpace(mesh, 'P', 1)

# 2. Boundary Conditions (Bridge dono ends se fixed hai)
def clamped_boundary(x, on_boundary):
    return on_boundary and (near(x[0], 0) or near(x[0], 10))

bc = DirichletBC(V, Constant((0, 0, 0)), clamped_boundary)

# 3. Define Stress & Strain (Physics Formulas)
def epsilon(u):
    return 0.5*(grad(u) + grad(u).T)

def sigma(u):
    lambda_ = 1.25
    mu = 1.0
    return lambda_*div(u)*Identity(d) + 2*mu*epsilon(u)

# 4. Load apply karen (Ye value hum Kafka/Trigger se le sakte hain)
u = TrialFunction(V)
d = u.geometric_dimension()
v = TestFunction(V)
f = Constant((0, 0, -0.5)) # Bridge par niche ki taraf wazan (Gravity/Traffic)
T = Constant((0, 0, 0))
a = inner(sigma(u), epsilon(v))*dx
L = dot(f, v)*dx + dot(T, v)*ds

# 5. Solve Simulation
u = Function(V)
solve(a == L, u, bc)

# 6. Save result (Isay hum baad mein ParaView mein dekh sakte hain)
file = File("bridge_stress.pvd")
file << u
print("Simulation Complete: Stress map saved as bridge_stress.pvd")