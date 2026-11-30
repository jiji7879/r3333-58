"""Reader/writer for the .mc (multicode) catalogue format.

Format, established here by testing every plausible bit order against the
triangle-free condition on all 119 catalogue entries (only one order works):

  line[0]  = chr(63 + n)
  line[1]  = chr(63 + 3)              number of colours
  line[2:] = 2 bits per edge, 3 edges per character, most significant pair
             first; bits are read from (ord(ch) - 63) as a 6-bit value.
  edge order: (i,j) for j = 1..n-1, i = 0..j-1
  colour value = 2 bits minus 1  (so 0,1,2 are the colours)

Trailing bits of the last character are padding and are ignored.
"""


def decode_line(line, n=None, ncolours=3):
    line = line.strip()
    if n is None:
        n = ord(line[0]) - 63
    assert ord(line[1]) - 63 == ncolours, 'unexpected colour count'
    npairs = n * (n - 1) // 2
    vals = []
    for ch in line[2:]:
        v = ord(ch) - 63
        assert 0 <= v < 64, (ch, v)
        vals += [(v >> 4) & 3, (v >> 2) & 3, v & 3]
    assert len(vals) >= npairs
    vals = vals[:npairs]
    m = [[-1] * n for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            c = vals[k] - 1
            assert 0 <= c < ncolours, ('bad colour', c, k)
            k += 1
            m[i][j] = m[j][i] = c
    return m


def encode_matrix(m, ncolours=3):
    n = len(m)
    vals = []
    for j in range(1, n):
        for i in range(j):
            vals.append(m[i][j] + 1)
    while len(vals) % 3:
        vals.append(0)
    out = [chr(63 + n), chr(63 + ncolours)]
    for k in range(0, len(vals), 3):
        v = (vals[k] << 4) | (vals[k + 1] << 2) | vals[k + 2]
        out.append(chr(63 + v))
    return ''.join(out)


def load(path, n=None):
    """Return a list of colour matrices."""
    out = []
    for line in open(path).read().splitlines():
        line = line.strip()
        if not line:
            continue
        out.append(decode_line(line, n))
    return out
