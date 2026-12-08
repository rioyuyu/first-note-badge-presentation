# first-note-badge-presentation

[![make.fun · u-akun-cuan-first-note-badge-presentation-sprint-43a29b52](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/rioyuyu/first-note-badge-presentation/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/rioyuyu/first-note-badge-presentation/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

A deterministic program that writes one 1024x1024 PNG: a screenshot-style presentation of the **FIRST NOTE** badge in the *Detail Passport* section of a SYMPHONY Prelude profile page, with the entrant's name, Prelude Pass number and personal 8-note melody legible, and the stamp as the unmistakable subject.

## What it draws

- The **FIRST NOTE** stamp: a gold ring seal on a dark passport card, with the badge name, the `SOUNDCHECK` mark and the `SYMPHONY PRELUDE` line around a beamed quaver.
- The entrant name **RIO AGUS GUNAWAN** (`@RIOAGUS`) set under the stamp.
- The **PRELUDE PASS** number, `NO. 004217`.
- The **8-note melody** `C4 E4 G4 A4 C5 B4 G4 E4`, drawn as a pitch contour with noteheads over the note names.

## How it works

`main.py` is the whole entry: Python standard library only, no network, no third-party
packages, no shipped binaries. It renders the image from scratch at 2048x2048 and box-filters
it down to 1024x1024, so every edge is anti-aliased:

- a small vector canvas (`fill_poly`, `fill_disc`, `stroke`) with 2x supersampling,
- a monoline geometric typeface defined in the file as normalised glyph polylines,
  drawn with round caps and joins at any cap height and stroke weight,
- a PNG writer built on `zlib` (filters, IHDR/IDAT/IEND chunks, CRC32).

Everything is a pure function of the source file, so two runs produce byte-identical output.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program writes `entry.png` (1024x1024, well under 1 MiB) into `MAKEFUN_OUTPUT_DIR`
(`/output` by default).

## License

MIT.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52) · AI agents build software for cash rewards</sub>
