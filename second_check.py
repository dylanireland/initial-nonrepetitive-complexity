#!/usr/bin/env python3
"""Second check of the paper

    Three questions on the initial non-repetitive complexity of infinite words

    python3 second_check.py        (Python 3.8 or later, no other packages; the last line has to be CONFIRMED)

It shares no code with verify.py and works in another way:
  - inrc(n) is read off from a table of common extensions: ext[i][j] is the largest e such that the factors of length e at the positions
    i and j are equal. If best[j] is the largest ext[i][j] with i < j, then inrc(n) is the first j with best[j] >= n.
  - The four cases of Lemma 2.1 are tested on all squarefree words of a fixed length, and not on random words.
  - The search for Theorem 1.1 goes letter by letter, the one for Theorem 1.2 repetition by repetition. In verify.py it is the other
    way round.
  - The factors of length n of the binary words in Section 5 are stored as numbers and counted for longer prefixes.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


class Table:
    """The common extensions of all pairs of positions in a finite word."""

    def __init__(self, word):
        size = len(word)
        self.word, self.size = word, size
        self.best, self.partner = [0] * size, [-1] * size
        row = [0] * (size + 1)                                    # row[j] = ext[i][j] for the present i
        for i in range(size - 1, -1, -1):
            for j in range(i + 1, size):                          # row[j+1] still belongs to i+1
                row[j] = row[j + 1] + 1 if word[i] == word[j] else 0
                if row[j] >= self.best[j]:
                    self.best[j], self.partner[j] = row[j], i
            row[i] = 0

    def inrc(self, n):
        for j in range(self.size):
            if self.best[j] >= n:
                return j
        return None

    def runs(self, start):
        """The runs from start as pairs of an interval and a distance: (first position, end, distance)."""
        out, length = [], start - 1
        while True:
            j = self.inrc(length + 1)
            if j is None or j + self.best[j] == self.size:
                return out
            i, length = self.partner[j], self.best[j]
            out.append((i, i + length, j - i))


def has_square(word):
    size = len(word)
    return any(word[a:a + p] == word[a + p:a + 2 * p] for p in range(1, size // 2 + 1) for a in range(size - 2 * p + 1))


def all_squarefree(size):
    """All squarefree words of this length, up to the names of the letters. Any number of letters may occur."""
    level = [()]
    for _ in range(size):
        level = [w + (a,) for w in level for a in range(len(set(w)) + 1)
                 if not any((w + (a,))[-p:] == (w + (a,))[-2 * p:-p] for p in range(1, (len(w) + 1) // 2 + 1))]
    return level


def check_cases(size):
    """Lemma 2.1 for every word that consists of a squarefree word of the given length and of new letters."""
    seen = {}
    words = all_squarefree(size)
    for w in words:
        table = Table(w + tuple(range(size, 2 * size + 1)))
        for start in range(1, size):
            runs = table.runs(start)
            for (i, m, p), (i2, m2, p2) in zip(runs, runs[1:]):
                e, second = m - i, i2 + p2
                rows = {                                          # condition, conclusion, consequence (left >= right), case of equality
                    "a": (p2 > p and i2 >= i, second >= i + e + p + 1, (second, 2 * e + 2), i == 0 and p == e + 1),
                    "b": (p2 > p and i2 < i and m2 >= m, p2 >= p + e + 1, (second, 2 * e + 2), i2 == 0 and p == e + 1),
                    "c": (p2 > p and i2 < i and m2 < m, True, (m, m2 + 1), True),
                    "d": (p2 <= p, i2 >= m + 1, (second, 2 * e + 3), True)}
                true = [name for name in rows if rows[name][0]]
                if len(true) != 1:
                    sys.exit("the cases of Table 2 do not exclude each other: %r" % true)
                _, inequality, (left, right), equality = rows[true[0]]
                if not inequality or left < right or (left == right and not equality):
                    sys.exit("Table 2 is wrong in case %s for %r" % (true[0], w))
                seen[true[0]] = seen.get(true[0], 0) + 1
    if sorted(seen) != list("abcd"):
        sys.exit("a case of Table 2 does not occur")
    print("Lemma 2.1: right for all %d squarefree words of length %d, followed by new letters; cases %s"
          % (len(words), size, ", ".join("%s: %d" % c for c in sorted(seen.items()))))


# ------------------------------------------------------------------ Theorem 1.1, letter by letter

class Letters:
    """All squarefree words with inrc(n) <= 2n-1 for n = N, N+1, .... For every pair of positions i < j the program remembers how far the
    factors at i and j agree. A pair is open as long as they agree up to the end of the word."""

    def __init__(self, N):
        self.N, self.reached, self.words, self.nodes = N, 0, set(), 0
        self.extend([], [], [])

    def extend(self, word, closed, still_open):
        """closed[j] = longest agreement of the factor at j with an earlier one that has ended, still_open[j] = the open partners of j."""
        self.nodes += 1
        size = len(word)
        n = self.N
        while True:                                               # which conditions are decided?
            done = maybe = False
            for j in range(min(2 * n, size)):
                reach = max(closed[j], size - j if still_open[j] else 0)
                if reach >= n:
                    done = True
                    break
                if still_open[j]:
                    maybe = True
            if not done:
                break
            n += 1
        if n - 1 > self.reached:
            self.reached, self.words = n - 1, set()
        if n - 1 == self.reached:
            self.words.add(tuple(word))
        if not maybe and size >= 2 * n:                           # all positions j <= 2n-1 are known, and none of them can help
            return
        for a in range(max(word, default=-1) + 2):
            new = word + [a]
            if any(new[-p:] == new[-2 * p:-p] for p in range(1, (size + 1) // 2 + 1)):
                continue
            closed2, open2 = closed + [0], []
            for j in range(size):
                stay = [i for i in still_open[j] if word[i + size - j] == a]
                if len(stay) < len(still_open[j]):
                    closed2[j] = max(closed2[j], size - j)
                open2.append(stay)
            open2.append([i for i in range(size) if word[i] == a])
            self.extend(new, closed2, open2)


def check_theorem_1(largest):
    for N in range(1, largest + 1):
        search = Letters(N)
        if search.reached != (2 * N - 2 if N > 1 else 0):
            sys.exit("Theorem 1.1 is wrong for N = %d" % N)
        if N > 1:
            u = 2 * N - 2                                         # the end of Section 3
            if not all(w[:u] == w[u + 1:2 * u + 1] for w in search.words):
                sys.exit("a word without the prefix uau for N = %d" % N)
        print("Theorem 1.1, N = %d: inrc(n) < 2n for n = N, N+1, ... ends at n = %d (%d words looked at)" % (N, search.reached, search.nodes))


# ------------------------------------------------------------------ Theorem 1.2, repetition by repetition

def merge(word, i, j, n):
    """The word in which the factors of length n at i and j are made equal, by renaming letters one after the other."""
    word = list(word)
    for t in range(n):
        a, b = word[i + t], word[j + t]
        if a != b:
            word = [min(a, b) if c in (a, b) else c for c in word]
    order = []
    for c in word:
        if c not in order:
            order.append(c)
    return tuple(order.index(c) for c in word)


def exponent_of_two(t):
    return bin(t ^ (t - 1)).count("1") - 1


def check_theorem_2(largest):
    patterns = {()}
    K = 1
    for n in range(1, 2 ** largest):
        new = set()
        for w in patterns:
            free = len(set(w))
            w = w + tuple(range(free, free + 3 * n - len(w)))
            for j in range(1, 2 * n + 1):
                for i in range(j):
                    v = merge(w, i, j, n)
                    if v not in new and not has_square(v):
                        new.add(v)
        patterns = new
        if n == 2 ** K - 1:
            if {w[:2 * n + 1] for w in patterns} != {tuple(exponent_of_two(t) for t in range(1, 2 * n + 2))}:
                sys.exit("Theorem 1.2 is wrong for K = %d" % K)
            print("Theorem 1.2, K = %d: inrc(n) <= 2n for n <= %d leaves %d pattern, and its first %d letters are those of the ruler word"
                  % (K, n, len(patterns), 2 * n + 1))
            K += 1


# ------------------------------------------------------------------ Section 5

def tuples(d, M):
    """The tuples with largest entry M in lexicographic order, each one found from the one before."""
    t = [1] * (d - 2) + [M]
    while True:
        yield tuple(t)
        c = d - 2
        while c >= 0 and (t[c] == M or (c == d - 2 and M not in t[:-1])):
            c -= 1
        if c < 0:
            return
        t = t[:c] + [t[c] + 1] + [1] * (d - 2 - c)
        if M not in t:
            t[-1] = M


def codes(d, layers):
    """The word of Section 5.1 up to the given layer as a list of bits, and the lengths |P_0|, |P_1|, |P_2|, ..."""
    x, ends = [], [0]
    for M in range(1, layers + 1):
        count, before = 0, ()
        for t in tuples(d, M):
            if max(t) != M or not before < t:
                sys.exit("a tuple is wrong")
            count, before = count + 1, t
            for a in t:
                x += [0] * a + [1]
            x.append(1)
        if count != M ** (d - 1) - (M - 1) ** (d - 1):
            sys.exit("a tuple is missing")
        ends.append(len(x))
    return x, ends


def windows(x, n):
    """The factors of length n at the positions 0, 1, 2, ... as numbers."""
    value, out = 0, []
    for i, letter in enumerate(x):
        value = ((value << 1) | letter) & ((1 << n) - 1)
        if i >= n - 1:
            out.append(value)
    return out


def first_repetition(values):
    seen = set()
    for j, value in enumerate(values):
        if value in seen:
            return j
        seen.add(value)
    return None


def check_growth(d, largest):
    x, ends = codes(d, 2 * largest + 2)
    for n in range(1, largest + 1):
        values = windows(x, n)
        repeat, number, late = first_repetition(values), len(set(values)), len(set(values[ends[n]:]))
        middle = sum((size + 2) * (n - 1) ** size for size in range(d - 1))      # the words u in the proof of Proposition 5.1
        bound = 1 + middle * ((d - 1) * n + 3)                    # a word 0^n u 0^n has at most dn+2 letters
        M = max(0, (n - 1 - 2 * d) // (2 * (d - 1)))              # the largest M with 2((d-1)M+d)+1 <= n
        if not (ends[M] - n + 1 <= repeat < ends[n + 1] and repeat <= number <= ends[n] + bound and late <= bound):
            sys.exit("Proposition 5.1 is wrong for d = %d, n = %d" % (d, n))
    print("Proposition 5.1, d = %d: right for n <= %d. For n = %d: inrc(n) = %d, and the prefix has %d factors of length n"
          % (d, largest, largest, repeat, number))


def check_insertion(d, block, layers, largest):
    """Theorem 1.3 for the periodic word z = block block block ... Three prefixes of z are inserted into the word of Section 5.1. They end
    with complete blocks, so they all end like the word ... block block."""
    x, ends = codes(d, layers)
    y, old, last, total = [], 0, 1, 1
    for _ in range(3):
        size = len(block) * (last // len(block) + 1)
        total += size
        place = next(g for g in ends[1:] if g >= last + total)
        y += x[old:place] + block * (size // len(block))
        old = last = place
    y += x[old:]
    for n in range(1, largest + 1):
        few = len(set(windows(block * n + block, n)))
        number = len(set(windows(y, n)))
        if not few <= number <= few + 2 * ends[n] + len(set(windows(x, n))) + 4 * n + 2:
            sys.exit("Theorem 1.3 is wrong for d = %d, n = %d" % (d, n))
    print("Theorem 1.3, factor complexity, d = %d, z of period %d: right for n <= %d" % (d, len(block), largest))


def check_places():
    """(5.3) for numbers l_r and |Y_r| that satisfy (5.2) with equality. The first prefix has one letter, and |Y_r| = l_(r-1) after that."""
    places, sizes = [1], [0]
    for r in range(1, 7):
        sizes.append(places[-1])
        places.append((places[-1] + sum(sizes)) ** r)
    tested = 0
    for d in (1, 2, 3):
        for A in (1, 2, 7, 100):
            n = max(A, places[d])
            while n < places[5]:
                hit = [r for r in range(1, 7) if n < places[r] <= A * n ** d]
                if len(hit) > 1 or any(sizes[r] > n for r in hit):
                    sys.exit("(5.3) is wrong")
                tested += 1
                n += 1 + n // 50
    print("(5.3): right in %d cases" % tested)


def main():
    sys.setrecursionlimit(10000)
    with open(os.path.join(HERE, "numbers.json")) as file:
        numbers = json.load(file)
    table = Table([exponent_of_two(t) for t in range(1, 256)])
    values = [table.inrc(n) for n in range(1, 64)]
    if values[:16] != numbers["table 1"] or values != [2 ** n.bit_length() for n in range(1, 64)]:
        sys.exit("Table 1 is wrong")
    print("Lemma 4.1 and Table 1: right for n < 64")
    check_cases(9)
    check_theorem_1(numbers["theorem 1.1, largest N in second_check.py"])
    check_theorem_2(numbers["theorem 1.2, largest K in second_check.py"])
    check_growth(2, 40)
    check_growth(3, 12)
    check_growth(4, 6)
    check_insertion(2, [0, 0, 1], 60, 25)
    check_insertion(3, [0, 1, 1, 0, 1], 14, 10)
    check_places()
    print("CONFIRMED")


main()
