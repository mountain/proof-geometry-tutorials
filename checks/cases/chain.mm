$( Volume I, section 10.3. The two leaves are hypotheses.
   This standalone database tests composition, not derivability in set.mm. $)
$c wff |- -> <-> ( ) $.
$v P Q R A B Z $.
wp $f wff P $.
wq $f wff Q $.
wr $f wff R $.
wa $f wff A $.
wb $f wff B $.
wz $f wff Z $.
wi $a wff ( P -> Q ) $.
${
  first $e |- ( P <-> Q ) $.
  second $e |- ( Q <-> R ) $.
  bitri $a |- ( P <-> R ) $.
$}
${
  left $e |- ( ( A -> ( A -> ( B -> Z ) ) ) <-> ( A -> ( B -> Z ) ) ) $.
  right $e |- ( ( A -> ( B -> Z ) ) <-> ( B -> ( A -> Z ) ) ) $.
  chain $p |- ( ( A -> ( A -> ( B -> Z ) ) ) <-> ( B -> ( A -> Z ) ) ) $=
    wa wa wb wz wi wi wi
    wa wb wz wi wi
    wb wa wz wi wi
    left right bitri $.
$}
