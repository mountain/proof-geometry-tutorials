$c wff ( ) -> $.
$v p q x y $.
wp $f wff p $.
wq $f wff q $.
wx $f wff x $.
wy $f wff y $.
${
  $d p q $.
  disj $a wff ( p -> q ) $.
$}
$d x y $.
test $p wff ( x -> y ) $= wx wy disj $.
