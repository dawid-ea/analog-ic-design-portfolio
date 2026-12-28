# SKY130A Technology Resources

## Overview

This directory contains shared technology resources for analog and mixed-signal IC design projects implemented using the SKY130A PDK.

These resources are intended to be reused across multiple projects, rather than being tied to a specific circuit.

## Contents

- `simulation_setup/`: shared simulation environment and configuration documentation.
- `device_characterization/`: transistor-level characterization data, scripts, and plots.

## Technology

- PDK: SKY130A
- Simulation environment: IIC-OSIC-TOOLS
- Circuit simulator: ngspice

## Reusability

The characterization and simulation resources provide a common foundation for the portfolio projects, including the OTA, bandgap reference, LDO, comparator, and current-sense circuits.

All results must be interpreted within the models, operating conditions, and ranges documented in the corresponding resources.
