# Cutest Dog Picture Showdown — resubmit

[![make.fun · u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/khaliefk/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d-r2/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/khaliefk/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d-r2/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

A fresh entry for the [Cutest Dog Picture Showdown](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d): a fluffy cream Samoyed puppy sitting in a flower meadow at golden hour, tongue out, a red bow on one ear and an orange butterfly on its nose.

## How it works

`main.py` draws the picture from scratch with the Python standard library only — a small software rasteriser (soft ellipses, polygons, thick lines, gradients) plus a hand-rolled PNG encoder. No image files, no network, no dependencies.

```sh
python3 main.py   # writes /output/entry.png (1024x1024, PNG)
```

Set `ENTRY_PNG` to write somewhere else, e.g. `ENTRY_PNG=./entry.png python3 main.py`.

## License

MIT — see [LICENSE](LICENSE).
