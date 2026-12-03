# The legacy adaptive hybrid rule has an unbounded ratio

The legacy `AdaptiveHybridRandomAlgorithm` at revision `43e2064` has an unbounded expected cost relative to the offline optimum, even with two fixed, unequal individual prices and a strictly discounted bundle. Its purchase decisions also violate the online information requirement in [the project brief](../CS29.pdf).

## Discrete model and legacy rule

Item $i$ has a positive integer purchase price $b_i$ and requires one unit of service on days $1,\ldots,d_i$, with unit rent. The bundle costs $B$. Under this demand model the offline optimum is

$$
\mathrm{OPT}(d_1,d_2)=\min\{d_1+d_2,\;b_1+d_2,\;d_1+b_2,\;b_1+b_2,\;B\}.
$$

An optimal offline strategy can move any purchase to the beginning and avoid rent for covered items. This gives the five costs above, as used by `OptimalOfflineAlgorithm`.

The [legacy implementation](../ski_rental_algorithms.py) draws $U$ uniformly from $[0,1]$, sets $X=\log(1+(e-1)U)$, and uses thresholds $Xb_1$, $Xb_2$, and $BX^{(b_1+b_2)/B}$. The cumulative distribution is $F(x)=(e^x-1)/(e-1)$ for $0\le x\le1$. The rule charges each active item's rent before checking thresholds for that day. When an option first qualifies, the rule compares the costs of the qualifying options, including all future rent on the other item for a single purchase. It returns the cheaper of the best qualifying option and full rental. Both outcomes end the decision loop.

## Exact expected cost on a fixed-price family

Take $(b_1,b_2,B)=(2,6,7)$ and $(d_1,d_2)=(5,N)$ for integers $N\ge8$. The prices satisfy $\max(b_1,b_2)<B<b_1+b_2$, and $\mathrm{OPT}=7$ for every $N$ in the family.

Let $a=(2/7)^{7/8}$ and $c=(4/7)^{7/8}$. Then $1/6<2/7<a<1/2<4/7<c<1$, with $a<1/2$ following from $2^{15}<7^7$. Here $a$ and $c$ are the largest values of $X$ for which the bundle qualifies on day 1 and day 2, respectively. On these days both items still have demand and, if no decision has been made, each item has accumulated one or two units of rent, respectively. The table uses the implementation's inclusive threshold comparisons.

| Draw $X$ | First decision | Total cost |
| --- | --- | ---: |
| $[0,a]$ | Buy the bundle on day 1. It costs $9$, below the day-1 single-purchase costs $N+3$ and $12$ when those options qualify. | $9$ |
| $(a,1/2]$ | Buy item 1 on day 1. This is the only option that qualifies. | $N+3$ |
| $(1/2,c]$ | Buy the bundle on day 2. No option qualifies on day 1, and on day 2 the bundle costs $11$, below the qualifying item 1 purchase cost $N+4$. | $11$ |
| $(c,1]$ | Buy item 1 on day 2. This is the only option that qualifies. | $N+4$ |

For a day-$t$ purchase of item 1, the rule charges $2t+2+(N-t)=N+t+2$. The minimum in each row is below the full rental cost $N+5$, so the guard accepts it. The rule returns immediately, which commits to renting item 2 through day $N$ after any single purchase of item 1.

The expected cost follows by weighting the four rows by their probabilities.

$$
\begin{aligned}
\mathbb E[C_N]={}&9F(a)+(N+3)(F(1/2)-F(a))\\
&+11(F(c)-F(1/2))+(N+4)(1-F(c)).
\end{aligned}
$$

The coefficient of $N$ is $F(1/2)-F(a)+1-F(c)\approx0.654491>0$. Thus $\sup_{N\ge8}\mathbb E[C_N]/\mathrm{OPT}=+\infty$. Even the fourth row alone gives $\mathbb E[C_N]/\mathrm{OPT}\ge (1-F(c))(N+4)/7$. Each demand pair is fixed independently of the random draw, so the conclusion holds against an oblivious adversary. A fixed additive allowance in a competitive guarantee cannot absorb linear growth with $N$ at fixed prices.

| $N$ | $\mathbb E[C_N]$ | $\mathbb E[C_N]/\mathrm{OPT}$ |
| ---: | ---: | ---: |
| 8 | 11.046050 | 1.578007 |
| 100 | 71.259219 | 10.179888 |
| 1,000 | 660.301092 | 94.328727 |

These values use the exact probability formula with rounded decimals. The unbounded statement concerns integer durations in the mathematical model. The implementation uses floating-point durations and `random.random()`. The high-cost intervals contain ordinary representable draws, and the regression tests check finite inputs with the implementation itself.

## The guard uses future demand

Keep the prices above and fix any $N\ge8$ before drawing randomness. Compare $(d_1,d_2)=(3,N)$ and $(5,N)$. Both items have demand through day 3 in both instances and the decision history through day 1 is the same. For $X\in(c,1]$, item 1 is the sole qualifying purchase on day 2 in both instances. Its computed cost is $N+4$ in both instances.

- With $(3,N)$, the guard compares $N+4$ with full rent $N+3$, rejects the purchase and returns full rent.
- With $(5,N)$, the guard compares $N+4$ with full rent $N+5$, accepts the purchase and returns $N+4$.

The purchase on day 2 therefore depends on demand after the common prefix. The day-2 probability of buying only item 1 is zero for $(3,N)$ and $1-F(c)$ for $(5,N)$. For $X\le c$, any first decision is either a day-1 purchase or a day-2 bundle purchase in both instances. This rules out the same observable day-2 action distribution on the common prefix, even without fixing the draw.

## Reproducing the implementation checks

```bash
python3 -m unittest discover -s tests -p 'test_legacy_counterexample.py' -v
```

The tests exercise both sides of the threshold boundaries on the actual legacy class, verify finite costs and probability-weighted ratios using the offline class, and check the decision messages for the common-prefix pair. The four-case derivation gives the general result. The one-day potential inequality discussed in [the earlier project notes](../PROJECT_DOCS.md) can fail when offline pays zero that day. The growing family establishes unboundedness directly from the total costs.
