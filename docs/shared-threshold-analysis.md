# Two-level ski rental with a shared threshold

For two items with fixed positive integer prices and unit requests, the shared-threshold policy with $X=1$ has cost at most $3\,\mathrm{OPT}$. The randomized implementation with its default 1,024-point distribution has expected cost at most approximately $2.541972281\,\mathrm{OPT}$. The continuous version has expected cost at most approximately $2.541494083\,\mathrm{OPT}$. Both expected-cost bounds hold for every finite request sequence fixed independently of the draw.

## Model and policy

There are two items, with individual purchase prices $b_1,b_2$ and a bundle price $B$. A request for either item can be rented for one unit. Paying $b_i$ covers the current request and all subsequent requests for item $i$. Paying the full $B$ covers the current request and all subsequent requests for either item. Earlier payments are sunk, including individual purchases made before a bundle purchase. Requests arrive one at a time in any order, and the horizon and future requests are unknown. The model in this analysis uses unit requests as a concrete version of the [CS29 project brief](../CS29.pdf).

Write $D_i$ for the total number of requests for item $i$. The offline optimum is

$$
\mathrm{OPT}=\min\{B,\ \min(D_1,b_1)+\min(D_2,b_2)\}.
$$

An offline schedule that buys the bundle can buy it on the first request and spend only $B$. Among schedules without the bundle, each item can be optimized separately by either renting all its requests or buying on its first request. An empty sequence has zero cost for both policies, so the cost inequalities apply there as well. Ratios are defined for nonempty sequences.

Fix one value $X=x\in(0,1]$ before the first request and use it for both individual thresholds and the bundle threshold. Let $d_i$ be the number of requests for item $i$ in the prefix including the current request. On a request for item $i$:

1. If an earlier purchase covers the request, serve it for zero.
2. Otherwise compute $H=\sum_{k=1}^2\min(d_k,xb_k)$. If $H\ge xB$, buy the bundle.
3. Otherwise, if $d_i\ge xb_i$, buy item $i$.
4. Otherwise, rent the current request.

The bundle takes priority when both thresholds are met. Individual purchases stay in the capped sum at $xb_i$. Once an item has been bought, its capped count has already reached $xb_i$ and can be held there on later covered requests. Prices, ownership and the current capped counts suffice to make every decision as the request arrives.

For example, set $(b_1,b_2,B)=(2,6,7)$, take the sequence `AABBBBBA` and use $x=1$. The policy rents the first `A`, buys `A` on its second request, and rents the first four `B` requests. At the fifth `B`, the capped sum is $2+5=7$, so the bundle covers that request and the final `A`. Total cost is $5+2+7=14$ and $\mathrm{OPT}=7$.

## Fixed-threshold bound

Fix a sequence and write $C(x)$ for the policy's cost on it with threshold $x$. For $0\le x\le1$, define

$$
H_D(x)=\sum_{i=1}^2\min(D_i,xb_i),\qquad
T(x)=\min\{xB,H_D(x)\}.
$$

Each summand of $H_D$ is continuous, nondecreasing, concave and piecewise linear. The minimum of $xB$ and $H_D(x)$ has these same properties. In particular, $T(0)=0$ and $T(1)=\mathrm{OPT}$. We will use the left derivative $T'_-(x)$ at every $x>0$, including at breakpoints and at $x=1$. The cost satisfies

$$
C(x)\le T(x)+2T'_-(x).
$$

**Rent.** At any rental of item $i$, its prefix count is below $xb_i$ and the capped sum is below $xB$. The cumulative rent on item $i$ is bounded by its prefix count and by $xb_i$, using its last rental if it has one. The same item-by-item bounds apply to cumulative rents through any prefix. At the last rental of the sequence, the capped sum therefore bounds the total rent, and at that request it is below $xB$. Since the item rents also sum to at most $H_D(x)$, the total rent is at most $T(x)$. With no rentals this bound follows from $T(x)\ge0$.

**Purchases without a bundle.** Before any bundle purchase the capped sum can change only at an uncovered request, where the policy tests it. If no bundle is bought, $H_D(x)<xB$. By continuity, $T$ agrees with $H_D$ in a left-hand neighborhood of $x$, so

$$
T'_-(x)=\sum_{i=1}^2 b_i\,\mathbf{1}_{\{D_i\ge xb_i\}}.
$$

Each item bought individually satisfies $D_i\ge xb_i$, so individual payments sum to at most $T'_-(x)$. Equality $D_i=xb_i$ contributes $b_i$ to the left derivative, as required for a purchase on the threshold.

**Purchases with a bundle.** If the policy buys the bundle, then $H_D(x)\ge xB$. For every $0<y\le x$,

$$
\frac{H_D(y)}{y}=\sum_{i=1}^2\min\{D_i/y,b_i\}\ \ge\ \frac{H_D(x)}{x}\ \ge\ B.
$$

Thus $T(y)=yB$ through $x$ and $T'_-(x)=B$, including when $H_D(x)=xB$. Immediately before the bundle-triggering request, the capped sum was below $xB$. If the prior individual purchases cost $S$, those items contribute $xS$ to that sum, so $S<B$. Total purchase spending is $S+B<2B=2T'_-(x)$.

These cases require no price ordering. For $B>b_1+b_2$ the capped sum cannot reach the bundle threshold. When $B=b_1+b_2$ it can reach it at equality. A bundle cheaper than an individual item can trigger on demand for that item alone.

## Deterministic and continuous guarantees

For $x=1$, concavity gives $T'_-(1)\le T(1)-T(0)=\mathrm{OPT}$. The fixed-threshold cost bound gives $C(1)\le3\,\mathrm{OPT}$.

For a continuous threshold, let $X$ have the density

$$
f(x)=\frac{e^{x/2}}{2(e^{1/2}-1)},\qquad 0<x\le1.
$$

It integrates to one and satisfies $2f'(x)=f(x)$. For a sequence fixed independently of $X$ (the oblivious adversary model), $T$ is fixed and its left derivative equals its ordinary derivative almost everywhere. Integration by parts gives

$$
\begin{aligned}
\mathbb{E}[C(X)]
&\le\int_0^1 (T(x)+2T'_-(x))f(x)\,dx\\
&=2[T(x)f(x)]_0^1+\int_0^1 T(x)(f(x)-2f'(x))\,dx\\
&=\frac{e^{1/2}}{e^{1/2}-1}\,\mathrm{OPT}.
\end{aligned}
$$

The deterministic and continuous constants are approached by the same family. For an integer $N\ge3$, let $b_1=b_2=N-1$ and $B=N$. Request item 1 exactly $N-1$ times, then item 2 once. The offline optimum is $N$. Item 1 is bought on request $\lceil x(N-1)\rceil$ since its capped sum alone is strictly below $xN$. The final request triggers the bundle since

$$
x(N-1)+\min\{1,x(N-1)\}\ge xN.
$$

The cost is $C(x)=2N-2+\lceil x(N-1)\rceil$. At $x=1$ the ratio is $3-3/N$. As $N$ grows, $C(x)/N$ converges uniformly on $(0,1]$ to $2+x$. Under the continuous density, its expectation therefore tends to $2+\mathbb E[X]=e^{1/2}/(e^{1/2}-1)$, using $\bigl(2xf(x)\bigr)'=(2+x)f(x)$.

## Finite distribution used by the code

The [implementation](../shared_threshold.py) draws one threshold from $x_j=j/M$, $j=1,\ldots,M$, with $M=1024$ by default. Write $r=1+1/(2M)$. The probabilities are

$$
p_j=\frac{(r-1)r^{j-1}}{r^M-1}.
$$

These probabilities are proportional to the integer weights $w_j=(2M+1)^{j-1}(2M)^{M-j}$. The sampler draws an integer uniformly from $[0,\sum_jw_j)$ via `randrange` and finds the first cumulative weight strictly greater than that draw. The first $j$ weights sum to $(2M+1)^j(2M)^{M-j}-(2M)^M$, so the lookup and the subsequent threshold comparisons use integer arithmetic. The expected bound assumes uniform sampling over the specified integer range and a sequence independent of the draw. A fixed seed replays one deterministic draw and gives one realized cost.

Let $T_j=T(j/M)$. Concavity bounds the left derivative by the secant slope $M(T_j-T_{j-1})$. Therefore

$$
\begin{aligned}
\mathbb E[C(X)]
&\le\sum_{j=1}^M p_j\bigl((2M+1)T_j-2M T_{j-1}\bigr)\\
&=(2M+1)p_M T_M\\
&=\frac{r^M}{r^M-1}\,\mathrm{OPT}.
\end{aligned}
$$

The interior terms cancel because $(2M+1)p_j=2M p_{j+1}$, and $T_0=0$. For $M=1024$ this upper bound is $2.5419722806788486\,\mathrm{OPT}$ to the displayed precision. It converges to the continuous bound as $M\to\infty$.

The same input family also shows tightness for each fixed grid size, including the one used by the program. As $N$ grows, its cost ratio at $x_j$ tends to $2+j/M$. Averaging over the finite grid and using the same cancellation gives

$$
\lim_{N\to\infty}\frac{\mathbb E[C(X)]}{N}
=\sum_{j=1}^M p_j(2+j/M)
=\frac{1}{M}\sum_{j=1}^M p_j\bigl((2M+1)j-2M(j-1)\bigr)
=(2M+1)p_M=\frac{r^M}{r^M-1}.
$$

Thus the constant above is the supremum for this policy and its specified sampling distribution.

## Relation to prior work

The capped sum and bundle priority follow the structure of RDTSR in the equal-individual-price model of Zhang, Liu, Choi and Ji. This analysis uses unit requests and allows the two individual prices to differ, scaling each of the three purchase thresholds by the same draw. Wu, Bao and Yuan also study an equal-individual-price model. Their randomized policy fixes the individual threshold at the individual price and randomizes the bundle threshold. [Zhang et al., AAAI 2024, Section 3](https://arxiv.org/html/2402.06715#S3). [Wu, Bao and Yuan, AAAI 2021, Algorithm 3](https://ojs.aaai.org/index.php/AAAI/article/download/17429/17236).
