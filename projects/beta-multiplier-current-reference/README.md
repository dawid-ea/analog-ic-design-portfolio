# Beta-Multiplier Current Reference

## Overview

Design and physical implementation of a CMOS beta-multiplier current reference as part of the Analog Integrated Circuits course at Politecnico di Torino using Cadence Virtuoso. 

The project covers circuit design, schematic-level simulation, physical layout implementation, post-layout simulation, and layout-versus-schematic verification.

## Technology and Design Environment

The circuit was implemented using the ON Semiconductor (formerly AMI) 0.5 µm CMOS technology.

Technology and design kit information:

- **Technology:** ON Semiconductor (formerly AMI) 0.5 µm CMOS
- **Metal stack:** 2 polysilicon layers and 3 metal layers (2P3M)
- **Design kit:** NCSU design kit
- **Device models:** BSIM3 SPICE models, `n8bn` run
- **Design rules:** MOSIS scalable CMOS rules (SCMOS / SCMOS_SUBM)

The design kit includes the technology files and verification rules used in the laboratory environment.

## EDA Tools and Workflow

The design workflow used the following tools:

- **Cadence Virtuoso** – schematic capture, circuit design, layout implementation, and simulation environment.
- **Cadence Spectre** – circuit simulation.
- **Cadence Assura** – physical verification and extraction, including DRC, LVS, and EXT.

## Circuit Architecture

### Schematic

![Beta-Multiplier schematic](schematic/schematic_virtuoso.png)
![Start-up circuit](schematic/tb_with_startup.png)
The implemented circuit is based on a beta-multiplier current reference.

The design includes:

- Beta-multiplier core.
- Bias generation circuitry.
- PMOS cascode current mirror.
- Start-up circuit to prevent the unwanted zero-current operating point.
- Dummy devices for improved layout matching.

The target reference current was approximately 45 µA.

## Design and Layout Implementation

The circuit was designed using a MOSFET channel length of 1.8 µm.

The resistor was implemented using an N-WELL structure.

The physical layout uses matching-oriented techniques, including:

- Common-centroid and interdigitated device placement.
- Dummy devices.
- Multiple contacts to improve electrical connections.
- Extracted layout view for post-layout simulation.

### Physical Layout

![Beta-Multiplier layout](layout/layout.png)

## Simulation Results

Simulations were performed using Cadence Spectre.

The main analyses include:

- DC operating point and reference current.
- Start-up behavior.
- Temperature dependence.
- Supply-voltage sensitivity.
- Load and compliance behavior.
- Output characteristics.

Both schematic-level and post-layout results were examined where available.

### Reference Current

| Simulation | Reference current |
|---|---:|
| Schematic | 45.456 µA |
| Post-layout | Approximately 42.3 µA |

The post-layout current is approximately 7% lower than the schematic-level result.

### Start-up Behavior

The start-up simulations show the transition from the initial zero-current condition to the intended operating point.

The post-layout implementation exhibits a slightly slower start-up response than the schematic-level circuit.

### Temperature Behavior

The schematic-level reference current remains approximately 45 µA over the simulated temperature range from -20 °C to 80 °C.

Post-layout temperature behavior was also investigated.

### Supply and Load Behavior

The simulations investigate the dependence of the reference current on supply voltage and output load conditions.

The schematic-level current remains stable up to at least 3 V at the load in the simulated conditions.

## Physical Verification

Layout-versus-schematic verification was performed using Cadence Assura.

**LVS verification passed**, confirming consistency between the layout and the reference schematic.

## Repository Contents

```text
beta-multiplier-current-reference/
├── README.md
├── schematic/
├── simulation/
│   └── plots/
├── layout/
└── verification/
```

## Notes and Limitations

This repository contains selected design documentation, simulation results, layout views, and verification evidence.

The original Cadence OpenAccess design database is not included. Therefore, the repository does not provide a complete end-to-end reproducible design environment.

Technology files, proprietary device models, and other restricted design-kit materials are not redistributed.
