# NGA test containers

These small fixtures exercise source parsing without downloading operational
products or requiring Nova to be installed. They were copied from the existing
Nova NGA Imagery Reader examples during reader extraction.

- `sicd/`: a SICD 1.3 container for complex reads and summary metadata.
- `sidd/synthetic-v3-mono8.sidd`: a minimal SIDD 3 monochrome container.
- `sidd/point-target.sidd`: the existing planar detected-image example, used to
  verify native crop pixels, reference-point offsets and schema validation.
- `cphd/`: ordinary, multichannel and compressed phase-history containers.
- `crsd/`: SAR CF8 and receive-only CI4 containers, exercising both floating-point
  and integer I/Q decoding and per-vector amplitude factors.

Fixture reads must leave the original files unchanged. Test-generated crops and
malformed variants belong in temporary directories.
