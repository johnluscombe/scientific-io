# scientific-io-nasa-airborne

Scientific source readers for nasa-airborne.

Part of scientific-io; see the repository architecture and installation guide.

## AIRSAR

`AirsarReader(path, selection=1)` reads integrated POLSAR/TOPSAR compressed
Stokes products and TOPSAR DEM, VV amplitude, incidence and correlation files.
Reads are windowed and preserve source quantities. Polarimetry is normalized;
general calibration gain is not applied. Historical VAX, compressed scattering
matrix and AZIMUTH line order encodings are unsupported.
