
# SKY130A Device Characterization

## Overview

This directory contains reusable transistor-level characterization resources for analog IC design using the SKY130A PDK.

The characterization is designed to support gm/ID-based transistor sizing across multiple analog design projects.

## Contents

- `scripts/`: Python scripts used to generate lookup tables and plots.
- `plots/`: generated characterization plots.
- `data/`: documentation and access information for lookup table datasets distributed through GitHub Releases.

## Characterization Scope

The dataset includes:

- NFET and PFET devices.
- Multiple channel lengths.
- Gate-source voltage dependence.
- Drain-source voltage dependence.
- Body-bias conditions.
- Process corners.
- Temperature variations.

## Characterized Parameters

- Transconductance efficiency (gm/ID).
- Drain current per unit width (ID/W).
- Transit frequency (fT).
- Intrinsic gain (gm/gds).

## Reusability

These resources are intended for reuse across analog circuit projects implemented with the characterized SKY130A device models.

Their applicability is bounded by the characterized operating conditions and parameter ranges.
