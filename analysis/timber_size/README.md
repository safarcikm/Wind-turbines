# Doc 42: largest realistic wooden blades

- `timber_size.py` sizes the doc 33 timber builds (carved, carved + carbon strips, veneer shell; Douglas fir)
  and the doc 35 carbon-cap reference on the M8 blade scaled from Ø4 to Ø16 m (constant tip speed, loads by similarity,
  gravity edge fatigue from each blade's own mass). Writes `results/timber_size.json` (~4 min).
- `plot_size.py` draws `results/W01-size.png`.

Needs numpy, scipy, matplotlib. Imports `analysis/turbine_6kw/timber6.py`, `analysis/blade/blade.py` and
`analysis/variant_m8/common.py` unchanged.
