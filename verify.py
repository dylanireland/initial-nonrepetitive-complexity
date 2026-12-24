#!/usr/bin/env python3
"""Checks the statements of the paper

    Three questions on the initial non-repetitive complexity of infinite words

on small cases. The numbers of theorems, lemmas and tables are those of the paper.

    python3 verify.py        (Python 3.8 or later, no other packages; the last line has to be CONFIRMED)

A word is a row of letters, and the letters are numbers here. Positions are counted from 0. The factor of length n at position i
consists of the letters at the positions i, i+1, ..., i+n-1. Read a word from left to right and stop at the first factor of length n
that has occurred before, at an earlier position. inrc(n) is the position where this factor begins. A square is a word of the form uu,
for example 1212, and a word is squarefree if it does not contain a square.

What is claimed:
  Theorem 1.1  In an infinite squarefree word, inrc(n) < 2n cannot be true for all n from N to 2N-1.
  Theorem 1.2  If a squarefree word has inrc(n) <= 2n for n = 1, ..., 2^K - 1, then its first 2^(K+1) - 1 letters are those of the
               ruler word 0 1 0 2 0 1 0 3 0 1 0 2 0 1 0 4 ..., up to the names of the letters.
  Theorem 1.3  For every d and every infinite word z over a finite alphabet there is a word y for which inrc(n) grows like the power
               n^d, and the number of all factors of length n of y is larger than that of z by at most a constant times n^d.

Two searches go through all possibilities for small N and K. The other tests check the steps of the proofs on examples.
The file numbers.json contains the numbers that are printed in the paper.
"""
import json
import os
import random
from itertools import product


# ------------------------------------------------------------------ words

def squarefree(w):
    for p in range(1, len(w) // 2 + 1):
        equal = 0                                  # number of successive positions t with w[t] = w[t+p]
        for t in range(len(w) - p):
            equal = equal + 1 if w[t] == w[t + p] else 0
            if equal == p:
                return False
    return True


def ends_with_square(w):
    n = len(w)
    return any(w[n - p:] == w[n - 2 * p:n - p] for p in range(1, n // 2 + 1))


def inrc(w, n):
    """inrc(n) for every infinite word that begins with w. None, if w is too short to decide it."""
    seen = set()
    for j in range(len(w) - n + 1):
        factor = tuple(w[j:j + n])
        if factor in seen:
            return j
        seen.add(factor)
    return None


def factors(w, n):
    return {w[i:i + n] for i in range(len(w) - n + 1)}


def ruler(length):
    word, letter = [], 0
    while len(word) < length:
        word = word + [letter] + word
        letter += 1
    return word[:length]


def random_squarefree(letters, length, rng):
    """A squarefree word. Letters are chosen at random, and taken back when there is no way to go on."""
    word, choices = [], [rng.sample(range(letters), letters)]
    while len(word) < length:
        if not choices[-1]:
            choices.pop()
            word.pop()
            continue
        word.append(choices[-1].pop())
        if ends_with_square(word):
            word.pop()
        else:
            choices.append(rng.sample(range(letters), letters))
    return word


# ------------------------------------------------------------------ Section 2: the runs and the four cases of Table 2

def runs_from(w, N):
    """The runs from N, as far as the prefix w decides them: triples (i, p, e)."""
    runs, e = [], N - 1
    while True:
        n = e + 1
        j = inrc(w, n)
        if j is None:
            return runs
        i = next(i for i in range(j) if w[i:i + n] == w[j:j + n])
        e = n
        while j + e < len(w) and w[i + e] == w[j + e]:
            e += 1
        if j + e == len(w):
            return runs
        runs.append((i, j - i, e))


def case_of_step(run, following):
    """The case of Table 2 for two successive runs. Stops with an error if an inequality of the table is wrong."""
    (i, p, e), (i2, p2, e2) = run, following
    j2 = i2 + p2
    assert e <= p - 1 and e + 1 <= e2 <= p2 - 1 and i + p <= j2                       # (2.2) and (2.3)
    if p2 <= p:
        assert i2 >= i + e + 1 and j2 >= 2 * e + 3
        return "d"
    if i2 >= i:
        assert j2 >= i + e + p + 1 and j2 >= 2 * e + 2
        assert j2 > 2 * e + 2 or (i == 0 and p == e + 1)
        return "a"
    if i2 + e2 >= i + e:
        assert p2 >= p + e + 1 and j2 >= 2 * e + 2
        assert j2 > 2 * e + 2 or (i2 == 0 and p == e + 1)
        return "b"
    return "c"


def test_lemma():
    rng = random.Random(2026)
    words = [random_squarefree(letters, 260, rng) for letters in (3, 3, 3, 4, 4, 5, 6, 8, 12) for _ in range(4)] + [ruler(1023)]
    count = dict.fromkeys("abcd", 0)
    for w in words:
        assert squarefree(w)
        for N in range(1, 41):
            runs = runs_from(w, N)
            for k in range(len(runs) - 1):
                count[case_of_step(runs[k], runs[k + 1])] += 1
    assert min(count.values()) > 0
    print("Lemma 2.1: right for %d pairs of successive runs in %d squarefree words, cases %s"
          % (sum(count.values()), len(words), ", ".join("%s: %d" % c for c in count.items())))
    example = [0, 1, 2, 3, 0, 1, 4, 2, 3, 0, 1, 2, 3, 0, 5]                             # the example at the end of Section 2
    assert squarefree(example) and runs_from(example, 4) == [(2, 5, 4), (0, 9, 5)]
    assert case_of_step((2, 5, 4), (0, 9, 5)) == "c"


# ------------------------------------------------------------------ Section 3: Theorem 1.1

def identify(w, i, j, n):
    """Make the factors of length n at i and j equal and change nothing else. New names of the letters: 0, 1, 2, ..."""
    parent = {letter: letter for letter in w}

    def root(a):
        while parent[a] != a:
            a = parent[a]
        return a
    for t in range(n):
        a, b = root(w[i + t]), root(w[j + t])
        parent[max(a, b)] = min(a, b)
    names = {}
    return tuple(names.setdefault(root(a), len(names)) for a in w)


def search_repetitions(N):
    """All ways to have inrc(n) <= 2n-1 for n = N, N+1, ... in a squarefree word. A pattern is a word in which two letters are equal only
    if they have to be. Every squarefree word with this property arises from one of the patterns by a map of the letters. Returns the
    largest n that can be reached and the patterns that are left there."""
    patterns, n = {()}, N
    while True:
        longer = set()
        for w in patterns:
            first = max(w, default=-1) + 1
            w = w + tuple(range(first, first + 3 * n - 1 - len(w)))                    # the condition uses 3n-1 positions
            for j in range(n + 1, 2 * n):
                for i in range(j - n):                                                 # j - i > n, see (1.1)
                    v = identify(w, i, j, n)
                    if v not in longer and squarefree(v):
                        longer.add(v)
        if not longer:
            return n - 1, patterns
        patterns, n = longer, n + 1


def test_theorem_1(data):
    for N in range(2, data["theorem 1.1, largest N in verify.py"] + 1):
        last, patterns = search_repetitions(N)
        assert last == 2 * N - 2, "Theorem 1.1 is wrong"
        assert len(patterns) == 1
        w = next(iter(patterns))
        u = list(range(2 * N - 2))                                                     # the end of Section 3: only u a u is left
        assert list(w[:4 * N - 3]) == u + [2 * N - 2] + u and len(set(w)) == len(w) - len(u)
        print("Theorem 1.1, N = %d: inrc(n) < 2n is possible up to n = %d, and only if the word begins with uau, |u| = %d"
              % (N, last, len(u)))
    for N in range(2, 41):
        u = list(range(2 * N - 2))
        w = u + [2 * N - 2] + u + list(range(2 * N - 1, 6 * N))
        assert squarefree(w) and all(inrc(w, n) == 2 * N - 1 < 2 * n for n in range(N, 2 * N - 1)) and inrc(w, 2 * N - 1) is None
    print("End of Section 3: the number 2N-1 is best possible, tested for N <= 40")


# ------------------------------------------------------------------ Section 4: the ruler word and Theorem 1.2

def test_ruler(data):
    w = ruler(2047)
    assert squarefree(w)
    for k in range(1, 10):
        assert all(inrc(w, n) == 2 ** k for n in range(2 ** (k - 1), 2 ** k))
    assert [inrc(w, n) for n in range(1, 17)] == data["table 1"]
    assert runs_from(w, 1)[:9] == [(0, 2 ** k, 2 ** k - 1) for k in range(1, 10)]
    print("Lemma 4.1 and Table 1: right for n < 512, first values", data["table 1"])


def condition(w, n, bound):
    """Is inrc(n) <= bound for the words that begin with w? True, False, or None if this is not decided yet."""
    partly = False
    for j in range(1, bound + 1):
        if j >= len(w):
            return None
        known = w[j:j + n]
        if any(w[i:i + len(known)] == known for i in range(j)):
            if len(known) == n:
                return True
            partly = True
    return None if partly else False


def search_letters(K):
    """All squarefree words with inrc(n) <= 2n for n = 1, ..., 2^K - 1, letter by letter. A new letter gets the next free number, and
    it is always allowed. Returns the different prefixes of length 2^(K+1) - 1 and the number of words that were looked at."""
    last, found, nodes = 2 ** K - 1, set(), 0
    stack = [([], 1)]                                                                   # a word, and the first n that is not decided
    while stack:
        w, n = stack.pop()
        nodes += 1
        while n <= last:
            answer = condition(w, n, 2 * n)
            if answer is not True:
                break
            n += 1
        if n > last:
            found.add(tuple(w[:2 * last + 1]))
        elif answer is None:
            for letter in range(max(w, default=-1) + 2):
                if not ends_with_square(w + [letter]):
                    stack.append((w + [letter], n))
    return found, nodes


def test_theorem_2(data):
    for K in range(1, data["theorem 1.2, largest K in verify.py"] + 1):
        found, nodes = search_letters(K)
        assert found == {tuple(ruler(2 ** (K + 1) - 1))}, "Theorem 1.2 is wrong"
        w = ruler(2 ** (K + 1) - 2) + list(range(100, 100 + 2 ** (K + 2)))               # the last condition is needed
        assert squarefree(w) and all(inrc(w, n) <= 2 * n for n in range(1, 2 ** K - 1))
        print("Theorem 1.2, K = %d: the conditions for n <= %d force the first %d letters of the ruler word (%d words looked at)"
              % (K, 2 ** K - 1, 2 ** (K + 1) - 1, nodes))


# ------------------------------------------------------------------ Section 5: words with small factor complexity

def code(t):
    return "".join("0" * a + "1" for a in t) + "1"


def layer(d, M):
    return "".join(code(t) for t in product(range(1, M + 1), repeat=d - 1) if max(t) == M)


def between(d, n):
    """The words u in the proof of Proposition 5.1: at most d-2 blocks with less than n zeros, and between them 1 or, once, 11."""
    words = []
    for size in range(d - 1):
        for blocks in product(range(1, n), repeat=size):
            for double in range(-1, size + 1):
                ones = ["11" if place == double else "1" for place in range(size + 1)]
                words.append(ones[0] + "".join("0" * h + one for h, one in zip(blocks, ones[1:])))
    return words


def test_codes():
    for d, largest in ((2, 24), (3, 9), (4, 6)):
        P = [""]
        for M in range(1, largest + 4):
            P.append(P[-1] + layer(d, M))
            assert 2 * len(P[M]) == M ** (d - 1) * ((d - 1) * (M + 1) + 2 * d)
        for M in range(1, largest + 1):
            size = 2 * ((d - 1) * M + d) + 1                                          # 2q+1
            where = {}
            for i in range(len(P[M + 2]) - size + 1):
                where.setdefault(P[M + 2][i:i + size], []).append(i)
            assert all(len(where[P[M][i:i + size]]) == 1 for i in range(len(P[M]) - size + 1))
        for n in range(1, largest + 1):
            x = P[n + 3]
            family = {"0" * n}.union(*(factors("0" * n + u + "0" * n, n) for u in between(d, n)))
            assert {x[i:i + n] for i in range(len(P[n]), len(x) - n + 1)} <= family
            value, complexity = inrc(x, n), len(factors(x, n))
            assert value < len(P[n + 1]) and value <= complexity <= len(P[n]) + len(family)
            before = {x[len(P[M]) - n:len(P[M])] for M in range(n, n + 3)}              # (5.1)
            after = {(x + layer(d, n + 4))[len(P[M]):len(P[M]) + n] for M in range(n, n + 4)}
            assert len(before) == len(after) == 1
        print("Proposition 5.1 and (5.1), d = %d: right for n <= %d. For n = %d: inrc(n) = %d" % (d, largest, largest, value))


# ------------------------------------------------------------------ Section 5: insertion of other words

def fibonacci_words(length):
    f = ["0", "01"]
    while len(f[-1]) < length:
        f.append(f[-1] + f[-2])
    return f


def thue_morse(length):
    return "".join(str(bin(t).count("1") % 2) for t in range(length))


def all_words(largest):
    return "".join("".join(w) for k in range(1, largest + 1) for w in product("01", repeat=k))


def test_factor_complexity():
    """c_z(n) <= c_y(n) <= c_z(n) + 2 gamma n^d + c_x(n) + 4n + 2 for the word y with three inserted prefixes of z, the last one with at
    least 5000 letters. The words z are 000..., the Thue-Morse word and the product of all words in the order of their lengths. The end of
    every inserted prefix is the end of tail = ... z'_3 z'_2 z'_1, as in (5.2)."""
    choices = [("000...", "0" * 6000, "0" * 6000), ("the Thue-Morse word", thue_morse(4 ** 7), thue_morse(4 ** 6)[::-1]),
               ("a word with all factors", all_words(11), "0" * 10)]
    f = fibonacci_words(60000)
    for d in (1, 2, 3):
        if d == 1:
            x, good = f[-1], [len(f[k]) for k in range(2, len(f) - 2, 2)]
        else:
            parts = [layer(d, M) for M in range(1, 200 if d == 2 else 30)]
            x, good = "".join(parts), [sum(map(len, parts[:k])) for k in range(1, len(parts))]
        for name, z, tail in choices:
            y, old, last, total = "", 0, 1, 1
            for r in range(3):
                end, least = tail[-min(last, len(tail)):], 5000 if r == 2 else last
                size = next(m for m in range(least, len(z) + 1) if z[:m].endswith(end))
                total += size
                place = next(g for g in good if g >= last + total)
                y += x[old:place] + z[:size]
                old = last = place
            y += x[old:old + 2000]
            for n in range(1, 11):
                early = n if d == 1 else len("".join(layer(d, M) for M in range(1, n + 1)))
                c_x, c_y, c_z = len(factors(x[:old + 2000], n)), len(factors(y, n)), len(factors(z[:size], n))
                assert c_z <= c_y <= c_z + 2 * early + c_x + 4 * n + 2
        print("Theorem 1.3, factor complexity, d = %d: right for n <= 10 and three words z. The last word y has length %d" % (d, len(y)))


def test_insertion():
    """The function inrc of y. Words are inserted at random into four words x, at most one of them at a position larger than n. It has at
    most n letters, and the words inserted at positions up to m have together at most m letters. As in the proof, the first two equal
    factors of length 7n are divided into seven pieces, and there must be a number s such that the pieces with number s are not touched."""
    rng = random.Random(1507)
    random_word = "".join(rng.choice("01") for _ in range(6000))
    sources = [("".join(layer(2, M) for M in range(1, 110)), 12), ("".join(layer(3, M) for M in range(1, 26)), 6),
               (fibonacci_words(6000)[-1], 40), (random_word, 12)]
    first = second = 0
    for x, largest in sources:
        for _ in range(300):
            n = rng.randint(2, largest)
            places = sorted(rng.sample(range(1, n + 1), rng.randint(0, min(3, n)))) + [rng.randint(n + 1, 15 * n)]
            y, inserted, old = "", [], 0
            for place in places:                                                       # insert before the letter x[place]
                size = rng.randint(0, min(n, place - sum(inserted)))
                y += x[old:place] + "".join(rng.choice("01") for _ in range(size))
                inserted += [False] * (place - old) + [True] * size
                old = place
            y += x[old:]
            inserted += [False] * (len(x) - old)
            in_y = [a for a in range(len(y)) if not inserted[a]]                       # in_y[m] = position of the letter x[m] in y
            j = inrc(x, 7 * n)
            if j is not None:
                i = x.find(x[j:j + 7 * n])
                free = [s for s in range(7) if not any(a + s * n < place < a + s * n + n for a in (i, j) for place in places)]
                a, b = in_y[i + free[0] * n], in_y[j + free[0] * n]
                assert a < b <= 2 * (j + 6 * n) and y[a:a + n] == y[b:b + n] and inrc(y, n) <= b
                first += 1
            j = inrc(y, 7 * n)
            if j is not None:
                i = y.find(y[j:j + 7 * n])
                free = [s for s in range(7) if not any(any(inserted[a + s * n:a + s * n + n]) for a in (i, j))]
                a, b = in_y.index(i + free[0] * n), in_y.index(j + free[0] * n)
                assert a < b <= j + 6 * n and x[a:a + n] == x[b:b + n] and inrc(x, n) <= b
                second += 1
    assert first > 300 and second > 300
    print("Theorem 1.3, function inrc: the steps of the two bounds are right in %d and %d random tests" % (first, second))


if __name__ == "__main__":
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers.json")) as file:
        numbers = json.load(file)
    test_ruler(numbers)
    test_lemma()
    test_theorem_1(numbers)
    test_theorem_2(numbers)
    test_codes()
    test_factor_complexity()
    test_insertion()
    print("CONFIRMED")
