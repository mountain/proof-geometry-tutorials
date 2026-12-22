$v P Q $.
$c wff |- -> ( ) $.
wp $f wff P $.
wq $f wff Q $.
${
  maj $e |- ( P -> Q ) $.
  min $e |- P $.
  mp $a |- Q $.
$}
${
  maj2 $e |- ( Q -> P ) $.
  min2 $e |- Q $.
  demo $p |- P $= wq wp maj2 min2 mp $.
$}
