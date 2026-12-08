# Hardware Plan: GPU for the AI Assistant

## Goal
- Run the AI models on a GPU instead of the CPU so they're faster
- Use the ZimaBoard 2 as the host, with the GPU in an external dock

## What I have
- ZimaBoard 2
  - One PCIe slot, runs at PCIe 3.0 x2 (about 1.97 GB/s)
  - Slot is open-ended, so larger cards (x8/x16) physically fit but hang off the side
  - Two SATA ports built in
- NVIDIA RTX 3060 or 3060 Ti (not confirmed yet, check the sticker on the card or run `nvidia-smi`)
  - 3060 (regular): usually 12 GB VRAM, fits models up to about 13B parameters
  - 3060 Ti: 8 GB VRAM, fits models up to about 7 to 8B parameters
- 4 TB hard drive
- NVMe SSD and an SSD expansion card

## GPU dock
- Zima OCuLink GPU Docking Station, $179.90 USD, pre-order only (no ship date yet)
- Built-in 800W power supply, PCIe x16 slot for the card, OCuLink (PCIe 4.0 x4) connection
- Comes with: PCIe-to-OCuLink adapter (goes in the ZimaBoard's PCIe slot), OCuLink cable, GPU power cables, power cord
- Works with ZimaBoard 1 and 2; NVIDIA RTX cards are supported

## The problem
- The ZimaBoard has only one PCIe slot
- The SSD expansion card and the GPU adapter can't both use it

## Option A: SSD on SATA (simplest, cheapest)
- Hard drive and SSD on the ZimaBoard's two SATA ports
- Dock's included PCIe-to-OCuLink adapter goes in the PCIe slot
- Extra cost: dock only (about $180)

## Option B: Keep NVMe with a PCIe switch card
- PCIe switch card (ASMedia ASM2824, no bifurcation needed) goes in the ZimaBoard's PCIe slot
- NVMe SSD goes in one M.2 slot on the switch card
- M.2-to-OCuLink adapter (2280 size, about $17 to $20) goes in the other M.2 slot
- Dock's OCuLink cable connects that adapter to the dock (the dock's included PCIe adapter isn't used)
- 4 TB hard drive goes on a ZimaBoard SATA port
- Switch card options:
  - I/O Crest / Syba SI-PEX40129: about $125 to $255 depending on seller
  - StarTech PEX8M2E2: about $184
  - Ableconn PEXM2-130: price not found; reviews mention some compatibility and overheating issues
- Total extra cost: about $325 to $455
- Risks: this combo hasn't been validated on a ZimaBoard, cheap switch cards can be hit or miss (buy with easy returns), and the GPU and SSD share the narrow PCIe 3.0 x2 link
- Bandwidth effect: model loading takes a few seconds longer; once loaded, the model runs on the GPU's memory and speed is barely affected

## Other hardware idea
- Considering three Dell/HP desktops (i5, 16 GB RAM) for a homelab cluster (Proxmox or Kubernetes)
- They can't combine into one faster computer for AI; splitting a model across CPU-only machines is slow
- A GPU in one of those desktops is another option, but check the power supply (often small, sometimes non-standard)

## Decisions still open
- Confirm the GPU model (3060 or 3060 Ti)
- Pick Option A or Option B
- Wait for the dock to ship
