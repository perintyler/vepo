# Coefficient reuse primarily shrinks storage

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. strip821 8631c71b809993716b423fc304faef8b1448d5a1a80ee38799515dd64c9b4bd7. Verified bash "$E/replay.sh" from Slot. Direct proof compilation, three variants, all 7575 face coefficients and tiny controls match.

Represent each positive polynomial by a degree offset, positive scale and a row starting at zero. Cache products by commutative pair of row identities, accumulating offsets and scales outside. For addition subtract the smaller offset and remove the gcd of the two scales. Include each remaining offset and relative scale in the commutative key. Retain the result's own new content. Sol supplied the counterexample 1+1 versus 1+t if relative shifts are dropped. Store the labelled graph separately. This applies [factorized arithmetic](https://www.cs.ox.ac.uk/dan.olteanu/papers/oz-icdt12.pdf) and hash-consing only to counts.

|variant|degree pairs|stored row positions|
|---|---:|---:|
|face815 direct|3575270|714200|
|translated gate keys|3558060|605662|
|also identify equal coefficient rows|3553605|591386|
|also normalize content|3552982|590136|

The prediction of halving the product work fails. Reuse removes only 0.62 percent of product pairs. The most expensive variant charges another 4441561 sort positions by comparison allowance and visits 602748 coefficients for gcds. Stored positions omit cache overhead. There is no evidence for a net work gain from the additional normalization. Next remove the count-spectrum dependency in tails816 via Boolean support and retain direct addressing of the winners.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence 54d0b97535e72e37da88c1970b79d35d8c58c3ab05c0f904a3eb7f41baf59784.
