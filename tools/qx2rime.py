from collections import defaultdict
from datetime import date
import sys

class Entry:
  __slots__ = ("h", "x", "n", "hh", "xh", "groups")

  def __init__(self, h, x, n, hh, xh):
    self.h = h
    self.x = x
    self.n = n
    self.hh = hh
    self.xh = xh
    # 第4列组词中，~ 代表当前字
    if hh and hh != "-":
      self.groups = {
        tok.replace("~", h)
        for tok in hh.split()
        if tok
      }
    else:
      self.groups = set()


chars = []
entries = []
by_char = defaultdict(list)

with open(sys.argv[1], "r", encoding="utf-8") as f:
  for line in f:
    line = line.rstrip("\n")
    if not line or line.startswith(";"):
      continue

    fields = line.split("\t")
    if len(fields) < 5:
      continue

    h, x, n, hh, xh = (s.strip() for s in fields[:5])
    if hh == "-" and xh != "": continue # 跳过旧拼写

    e = Entry(h, x, n, hh, xh)

    entries.append(e)
    by_char[h].append(e)
    chars.append(e)


def is_polyphonic(h):
  return len(by_char.get(h, [])) > 1


def weight_for(e):
  if e.hh == "":
    return 50
  if e.hh == "-":
    return 1
  return 5

def encode_word(word):
  codes = []
  for ch in word:
    candidates = by_char.get(ch)
    if not candidates:
      return None

    chosen = None

    # 1. 优先找组词中包含该完整词的读音
    for e in candidates:
      if word in e.groups:
        chosen = e
        break

    # 2. 否则使用第一个汉希提示为空的读音
    if chosen is None:
      for e in candidates:
        if e.hh == "":
          chosen = e
          break

    if chosen is not None:
      codes.append(chosen.x)

  return codes



if len(sys.argv) > 2:
  sys.stdout = open(sys.argv[2], "w", encoding="utf-8")

print(f"""---
name: xdi8
version: "{date.today().strftime("%Y.%m.%d")}"
sort: by_weight
vocabulary: essay-zh-hans
...
""")

# 输出单字
for e in chars:
  cols = [e.h, e.x]
  if is_polyphonic(e.h):
    cols.append(str(weight_for(e)) + "%")
  print("\t".join(cols))

# 输出多字词标音
seen_words = set()

for e in entries:
  if not e.hh or e.hh == "-":
    continue

  for tok in e.hh.split():
    word = tok.replace("~", e.h)

    if len(word) <= 1:
      continue
    if word in seen_words:
      continue

    codes = encode_word(word)
    if not codes:
      continue

    print("\t".join([word, " ".join(codes)]))
    seen_words.add(word)
