
# SKY130A Simulation Setup

## Overview

This directory documents the shared simulation environment used for analog circuit design with the SKY130A PDK.

## Environment

- Tool environment: IIC-OSIC-TOOLS
- PDK: SKY130A
- Simulator: ngspice

## Model Configuration

The simulation workflow uses the SKY130A device models and process corners provided by the PDK.

The characterized process corners include:

- TT
- FF
- SS
- FS
- SF

## Purpose

This setup is intended to provide a consistent simulation foundation across all SKY130A projects in the portfolio.

Project-specific testbenches and simulations remain inside their respective project directories.
