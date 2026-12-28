
# Characterization Data

The SKY130A gm/ID lookup table datasets are distributed as downloadable assets through the GitHub Releases section of this repository.

## Dataset Contents

- Nominal NFET and PFET lookup tables.
- PVT lookup tables covering the characterized process corners and temperatures.

## File Format

Lookup tables are provided in NumPy compressed archive format (`.npz`).

## Usage

Download the required dataset from the corresponding GitHub Release and load it using Python and NumPy.

The datasets are generated using the scripts documented in the `scripts/` directory.

## Dataset download

The complete SKY130A gm/ID characterization dataset is distributed through GitHub Releases.

**[Download SKY130A gm/ID Characterization v1.0](https://github.com/dawid-ea/analog-ic-design-portfolio/releases/tag/sky130A-gmid-v1.0)**

### Release contents

The release contains 32 NumPy `.npz` lookup-table files:

- **2 nominal datasets:** NFET and PFET, TT corner, 27 °C.
- **30 PVT datasets:** NFET and PFET, covering five process corners and three temperatures.

PVT datasets use the `pvt_` filename prefix to distinguish them from nominal datasets.

### Loading a dataset

The lookup tables can be loaded using Python and NumPy:

```python
import numpy as np

lut = np.load("nfet_01v8_tt_27.npz")

print(lut.files)
```

The returned `NpzFile` object provides access to the arrays stored in the dataset.

### Versioning

The dataset is distributed as a versioned GitHub Release. This keeps the characterization data separate from the source code and documentation while providing a stable download point.
