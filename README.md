# Three questions on the initial non-repetitive complexity of infinite words

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.10474](https://hexagonmath.org/2612.10474).

Take an endless row of letters and read it from left to right. How many different blocks of n letters do you see
before one of them comes back? J. Nicholson and N. Rampersad studied this number in 2016 and asked five
questions about it [1]. The first one was answered by Y. Bugeaud and D. H. Kim [2]. The paper in this
repository, [paper.tex](paper.tex), answers the next three.

## The number

Take the row 0 1 0 2 0 1 0 3 ... and n = 2. The blocks of two letters are

    01, 10, 02, 20, 01, ...

The fifth block is the first one that has been seen before, so the number is 4. It is called the initial
non-repetitive complexity of the row and written inrc(2) = 4.

A row is squarefree if no block in it is directly followed by a copy of itself. In a squarefree row a block of
n letters can come back only after more than n places, so inrc(n) is at least n + 1.

The row above goes on like this: the letter at place t says how often t can be divided by 2. It is squarefree
and is called the ruler sequence, because its letters look like the marks on a ruler.

    0 1 0 2 0 1 0 3 0 1 0 2 0 1 0 4 0 1 0 2 0 1 0 3 ...

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| inrc(n) | 2 | 4 | 4 | 8 | 8 | 8 | 8 | 16 | 16 |
| 2n | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 16 | 18 |

## The questions and the answers

- *Can inrc(n) grow more slowly for squarefree rows than in the examples of [1]?* In the examples inrc(n)/n comes
  close to 2 again and again, but in the long run not to a larger number. No squarefree row does better: for
  every N there is an n from N to 2N-1 with inrc(n) at least 2n. The number 2N-1 cannot be replaced by a smaller
  one.
- *Is the ruler sequence the only squarefree row with inrc(n) at most 2n for all n?* Yes, up to the names of the
  letters. If the inequality holds for n = 1, ..., 2^K - 1, then the first 2^(K+1) - 1 letters are those of the
  ruler sequence.
- *Are there rows for which inrc(n) grows like n^d, for every d = 1, 2, 3, ..., and how many different blocks of n
  letters can such a row have in total?* There are such rows. The total number has to grow at least as fast as
  n^d. This is the only restriction: every order of growth from n^d upwards that occurs for some row with
  finitely many letters occurs here too.

## The idea of the proof

Take the first block of some length that comes back. Extend both copies to the right as long as they agree. Then
do the same for the next length, and so on. Two repetitions with different distances p and p' cannot overlap in
|p - p'| or more places, because then there would be a block that is directly followed by its copy. This leaves
four cases for the way from one repetition to the next. If inrc(n) stays below 2n, only one of them is possible,
and in this case the right end of the repeated block moves to the left while the block gets longer. That cannot
go on for long.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about 15 seconds. The last line has to be
CONFIRMED. The program tries every way to keep inrc(n) below 2n for n = N, N+1, ... and finds that it always
ends at n = 2N-2, for N = 2 to 7. It builds all squarefree rows with inrc(n) at most 2n for n = 1 to 31, letter
by letter, and finds that their first 63 letters are always those of the ruler sequence. It also tests the
steps of the proofs on examples.

    python3 second_check.py

This takes a few seconds. It shares no code with the first program and does the two searches in another way. Both
programs run on GitHub after every change. They only cover small cases. That the statements hold in general rests
on the proofs, which do not use them.

## Earlier work, and what is open

- The function was introduced by T. K. S. Moothathu [3] and by Bugeaud and Kim [2]. Bugeaud and Kim proved that
  inrc(n) is at most n for all large n only if the row is periodic from some place on. This answers the first
  question of [1].
- The examples with three and five letters and the bound inrc(n) <= 2n for the ruler sequence are due to Nicholson
  and Rampersad [1].
- Open: is there a squarefree row with finitely many letters for which inrc(n) - 2n stays bounded? What is the
  smallest possible upper limit of inrc(n)/n if only cubes are forbidden, which are blocks that occur three times
  in a row?

How the work was made is stated in the Acknowledgments of the paper.

1. J. Nicholson and N. Rampersad, [Initial non-repetitive complexity of infinite
   words](https://arxiv.org/abs/1507.08206), *Discrete Applied Mathematics* 208 (2016), 114-122.
2. Y. Bugeaud and D. H. Kim, [A new complexity function, repetitions in Sturmian words, and irrationality
   exponents of Sturmian numbers](https://arxiv.org/abs/1510.00279), *Transactions of the American Mathematical
   Society* 371 (2019), 3281-3308.
3. T. K. S. Moothathu, [Eulerian entropy and non-repetitive subword
   complexity](https://doi.org/10.1016/j.tcs.2011.11.013), *Theoretical Computer Science* 420 (2012), 80-88.

The paper has the full list of references.

## License and citation

Programs and data: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
