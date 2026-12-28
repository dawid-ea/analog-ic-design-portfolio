# SKY130A Technology Resources

This directory contains shared technology-level resources for analog IC design projects implemented with the SKY130A PDK.

## Contents

- `device_characterization/` — reusable NMOS and PMOS characterization data, scripts, and plots.
- `simulation_setup/` — shared simulation environment documentation and configuration guidance.

## Scope

These resources are intended to support multiple analog design projects, including the two-stage OTA, bandgap reference, and LDO.

The device characterization covers multiple channel lengths, drain-source bias conditions, process corners, and temperatures. Its results are intended for reuse within the characterized operating ranges and the specific SKY130A models used.

## Simulation Environment

The characterization was performed using the project's IIC-OSIC-TOOLS environment, SKY130A PDK, and ngspice.

Refer to the subdirectory documentation for details about the simulation setup, characterization methodology, and generated datasets.
