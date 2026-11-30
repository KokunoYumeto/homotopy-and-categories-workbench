"""Statement-only finite algebra check for the 22-arrow CP^2 application.

Written without reading an existing proof/certificate. The assertion B L ~= CP^2
is deliberately not tested or reconstructed here; it is the granted D2 input.
Only Python's standard library is used. Run from any working directory.
"""

from itertools import product
import json
from pathlib import Path


I = tuple(range(3))
J = tuple(range(5))


def word(value):
    return tuple(int(c) for c in value)


def compose(f, g):
    """f after g."""
    return tuple(f[g[x]] for x in range(len(g)))


named = {
    "1": (I, J),
    "a": (word("002"), word("02200")),
    "b": (word("002"), word("41144")),
    "c": (word("010"), word("04034")),
    "d": (word("202"), word("03300")),
    "e": (word("202"), word("12211")),
    "f": (word("202"), word("40044")),
    "g": (word("212"), word("00334")),
}
for i, j in product(I, J):
    named[f"x{i}{j}"] = ((i,) * len(I), (j,) * len(J))

assert len(named) == len(set(named.values())) == 23
by_pair = {pair: name for name, pair in named.items()}


def mul_l(left, right):
    sigma, tau = named[left]
    sigma2, tau2 = named[right]
    result = (compose(sigma, sigma2), compose(tau2, tau))
    assert result in by_pair, (left, right, result)
    return by_pair[result]


def mul_op(left, right):
    return mul_l(right, left)


old = tuple("1abcdefg")
letters = tuple("abcdefg")
k_names = tuple(f"x{i}{j}" for i, j in product((0, 2), J))
m_names = old + k_names
l_names = tuple(named)

assert len(m_names) == 18
for x, y in product(l_names, repeat=2):
    z = mul_l(x, y)
    assert mul_l("1", x) == mul_l(x, "1") == x
for x, y, z in product(l_names, repeat=3):
    assert mul_l(mul_l(x, y), z) == mul_l(x, mul_l(y, z))

for m, n in product(m_names, repeat=2):
    assert mul_op(m, n) in m_names, (m, n)
for m, k in product(m_names, k_names):
    assert mul_op(m, k) in k_names
    assert mul_op(k, m) in k_names


def k(row_j, column_i):
    return f"x{column_i}{row_j}"


for j, i, jp, ip in product(J, (0, 2), J, (0, 2)):
    assert mul_op(k(j, i), k(jp, ip)) == k(j, ip)

# Every element of K generates K as a two-sided ideal. Every nonempty
# two-sided ideal of M intersects K, because K is a nonempty ideal.
for target in k_names:
    generated = {mul_op(mul_op(left, target), right)
                 for left, right in product(m_names, repeat=2)}
    assert generated == set(k_names)


def act(s, m):
    return named[m][0][s]


for s, m, n in product(I, m_names, m_names):
    assert act(act(s, m), n) == act(s, mul_op(m, n))
for s, i, j in product(I, (0, 2), J):
    assert act(s, k(j, i)) == i
for m in m_names:
    sigma, tau = named[m]
    assert {sigma[i] for i in (0, 2)} <= {0, 2}
    for j, i in product(J, (0, 2)):
        assert mul_op(m, k(j, i)) == k(tau[j], i)
        assert mul_op(k(j, i), m) == k(j, sigma[i])

# The compressed monoid has old elements and pairs (row in J, value in I).
compressed = old + tuple((j, s) for j, s in product(J, I))


def quotient(m):
    if m in old:
        return m
    sigma, tau = named[m]
    return (tau[0], sigma[0])


def mul_compressed(x, y):
    x_old, y_old = isinstance(x, str), isinstance(y, str)
    if x_old and y_old:
        return quotient(mul_op(x, y))
    if x_old:
        j, s = y
        return (named[x][1][j], s)
    if y_old:
        j, s = x
        return (j, act(s, y))
    return (x[0], y[1])


def to_l_op(x):
    return x if isinstance(x, str) else f"x{x[1]}{x[0]}"


assert len(compressed) == 23
assert set(map(to_l_op, compressed)) == set(l_names)
for x, y in product(compressed, repeat=2):
    z = mul_compressed(x, y)
    assert z in compressed
    assert to_l_op(z) == mul_op(to_l_op(x), to_l_op(y))
for x, y, z in product(compressed, repeat=3):
    assert mul_compressed(mul_compressed(x, y), z) == \
        mul_compressed(x, mul_compressed(y, z))

report = {
    "scope": "Independent finite algebra only; B L ~= CP^2 is a granted input.",
    "L_order": 23,
    "L_products_checked": 23 ** 2,
    "L_associativity_triples_checked": 23 ** 3,
    "M_order": 18,
    "K_order": 10,
    "right_action_size": 3,
    "C_arrow_count_including_identities": len(m_names) + 1 + len(I),
    "compressed_order": len(compressed),
    "compressed_isomorphism_products_checked": 23 ** 2,
    "compressed_associativity_triples_checked": 23 ** 3,
    "M_old_product_table_L_op": {
        x: {y: mul_op(x, y) for y in letters} for x in letters
    },
    "L_old_product_table": {
        x: {y: mul_l(x, y) for y in letters} for x in letters
    },
    "all_assertions_passed": True,
}
output_path = Path(__file__).with_name("finite_algebra_result.json")
output_path.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
