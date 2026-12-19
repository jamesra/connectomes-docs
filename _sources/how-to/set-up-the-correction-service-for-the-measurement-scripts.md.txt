---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/corrected_positions.py (open_stub, corrected_locations, apply_to_locations)
  - connectomes-docs:media/scripts/regenerate_correction_stubs.py (gRPC_Protos db6b7aa)
  - Viking:gRPC_Protos/SectionCorrection/section_correction_v2.proto (CorrectStructures)
---

# Set up the correction service for the measurement scripts

The scripts that measure cable length, branch angles and depth read each cell's corrected positions from the
section-correction service. Do this once per computer; every page that uses those scripts links here.

Why corrected: a measurement along a process adds up section-to-section jogs that are not in the tissue, so it uses
the corrected position ([Corrected positions in exports, 3D and skeletons](../explanation/corrected-positions-in-exports.md)).

## Set it up

1. Install the packages:

   % check: skip needs the live correction service
   ```console
   python -m pip install grpcio protobuf requests numpy pandas
   ```

2. Download these three files into the folder that holds the measurement scripts:
   {download}`corrected_positions.py <../../media/scripts/corrected_positions.py>`,
   {download}`correction_service_pb2.py <../../media/scripts/correction_service_pb2.py>` and
   {download}`correction_geometry_pb2.py <../../media/scripts/correction_geometry_pb2.py>`.
3. Set the service address, `host:port`, in an environment variable. Ask the volume's administrator for it. In a
   Windows terminal:

   % check: skip placeholder address
   ```console
   set VIKING_CORRECTIONS_URL=<host>:443
   ```

   In bash: `export VIKING_CORRECTIONS_URL=<host>:443`.
4. Run a script as its page says. Skeleton scripts write the answer's service version and the time its map was built
   into the file; record both when you publish a number.

## When it fails

| Message | Cause | Fix |
|---|---|---|
| `Set VIKING_CORRECTIONS_URL to the correction service's host:port.` | The variable is not set in this terminal | Step 3, in the terminal that runs the script |
| `ModuleNotFoundError: No module named 'grpc'` | `grpcio` is not installed | Step 1 |
| `ModuleNotFoundError: No module named 'correction_service_pb2'` | The three files are not next to the script | Step 2 |
| `StatusCode.UNAVAILABLE` | The address is wrong or the service is unreachable from this network | Check the address with the administrator; connect to the university network or VPN if asked |
