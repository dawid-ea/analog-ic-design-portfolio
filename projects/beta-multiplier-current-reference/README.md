# Beta-Multiplier Current Reference

## Overview

Design and physical implementation of a CMOS beta-multiplier current reference as part of the **Analog Integrated Circuits** course at **Politecnico di Torino** using **Cadence Virtuoso**.

The project includes transistor-level circuit design, bias generation, a PMOS cascode current mirror, startup circuitry, custom layout, physical verification, and post-layout analysis.

## Technology and Design Environment

The project was designed using the **ON Semiconductor (formerly AMI) 0.5 µm CMOS technology**, featuring a 2-poly, 3-metal (2P3M) process.

The laboratory design kit was provided by North Carolina State University.

- **Process:** ON Semiconductor (formerly AMI) 0.5 µm CMOS
- **Process configuration:** 2P3M
- **Device models:** BSIM3 SPICE models, `n8bn` run
- **Design rules:** MOSIS scalable CMOS rules (SCMOS / SCMOS_SUBM)

## EDA Tools and Workflow

The design and physical implementation were carried out using **Cadence Virtuoso**.

- **Cadence Virtuoso:** Schematic capture, circuit design, layout implementation, and simulation environment.
- **Assura DRC:** Design Rule Check.
- **Assura LVS:** Layout Versus Schematic verification.
- **Assura EXT:** Parasitic extraction from the physical layout.

The technology-specific verification and extraction files were provided as part of the laboratory design environment.

## Circuit Architecture

The implemented circuit consists of:

- Beta-multiplier core
- Bias generation network
- PMOS cascode current mirror
- Startup circuit
- Dummy devices and layout structures

## Design and Implementation

The project includes transistor sizing, operating-point analysis, startup behavior, current-reference performance, and custom physical implementation.

The layout uses common-centroid and interdigitated placement techniques where appropriate, together with dummy devices and extensive contacts.

The reference resistor is implemented using an N-WELL resistor.

## Simulation and Verification

The design was evaluated through schematic-level and post-layout simulations.

The main analyses include:

- Output reference current
- Output resistance
- Startup transient behavior
- Temperature dependence
- Supply sensitivity
- Schematic versus post-layout comparison

LVS was performed using Assura and passed.

## Key Results

| Parameter | Result |
|---|---:|
| Target reference current | ≈ 45 µA |
| Schematic reference current | ≈ 45.46 µA |
| Post-layout reference current | ≈ 42.3 µA |
| LVS | Passed |

The post-layout current differs from the schematic result due to the effects introduced by physical implementation and parasitics.

## Repository Contents

- `specifications/` — Project requirements and laboratory specifications.
- `schematic/` — Circuit schematic and simulation testbench.
- `simulation/` — Schematic and post-layout simulation results.
- `layout/` — Physical layout and extracted view.
- `verification/` — Physical verification results.
- `reports/` — Technical documentation and design analysis.

## Notes

The original Cadence design database is not included. The repository therefore documents the design process and results but does not claim complete end-to-end reproducibility.
