# Standalone proof: nilpotency and the Killing form

**Claim.** Let \(\mathfrak g\) be a finite-dimensional nilpotent Lie algebra over an arbitrary
field \(k\). Then its Killing form \(\kappa(x,y)=\operatorname{tr}((\operatorname{ad}x)
(\operatorname{ad}y))\) vanishes for all \(x,y\in\mathfrak g\).

**Proof.** Choose \(c\) such that \(\mathfrak g^{(c+1)}=0\), where \(\mathfrak g^{(0)}=
\mathfrak g\) and \(\mathfrak g^{(i+1)}=[\mathfrak g,\mathfrak g^{(i)}]\). For every \(z\),
\((\operatorname{ad}z)(\mathfrak g^{(i)})\subseteq \mathfrak g^{(i+1)}\). Thus
\(((\operatorname{ad}x)(\operatorname{ad}y))^{c+1}\) is a composition of \(2c+2\)
filtration-lowering operators, hence is zero. The trace of a nilpotent endomorphism on a finite-
dimensional space is zero over every field, so \(\kappa(x,y)=0\). This is elementary and does not
use Engel's or Cartan's theorem as an unidentified external hypothesis.

For nonzero \(\mathfrak g\), its Killing form cannot be a nondegenerate bilinear form used in
Getzler–Kapranov Example 2.3(a). This statement blocks only that possible route. It neither
asserts nonexistence of other nondegenerate forms nor refutes the standard cyclic structure of
the Lie operad, and it does not decide C4.

## Independent review and small case

Report `smx6kf36h/m2` independently supplied this argument; the coordinator checked every
filtration and trace step. Its Killing matrix for the three-dimensional Heisenberg algebra was
recomputed by both the member's SymPy script and the coordinator's CE scripts. Three derived
series dimensions are `(3,1,0)` and all entries of the Killing matrix are 0.
