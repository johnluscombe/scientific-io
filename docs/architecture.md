# How the pieces fit together

Think of a reader as a librarian. It knows how a scientific file is organized,
what its measurements mean, and which pages to retrieve. It does not decide
whether those pages belong in an image window, a table, or a line graph.

The dependencies flow in one direction:

```text
Nova reader adapters ─┐
                      ├─ scientific-io family packages ─ core
Future Spectra UI ─────┘
```

## Shared Python code

- Core describes arrays: identifiers, names, shapes, dimension labels, stored
  dtypes, and known sample units. Its protocol permits higher-dimensional data.
- Raster opens a selected band, validates limits, reads bounded source windows,
  handles missing samples, and interprets conservative physical coordinates.
- Capella recognizes embedded product identity and validates complex SLC or real
  GEC/GEO measurements. It preserves collection information and raw metadata.

NGA, NASA Airborne SAR, NISAR and arrays own their source interpretation too.
Each distribution owns its source tests. Synthetic fixtures travel with the Capella
package tests; they require neither a Nova checkout nor a real acquisition.

## Application adapters

Nova owns `SourceAdapter`, plugin manifests, channel-selector labels, ribbon
features, progress messages, display scaling, and JSON transport. In particular,
`supportsCrop`, `productType`, and `nova_family` are assigned by the plugin, not
by scientific-io. The generic Nova scientific worker still performs shared
analysis and visualization operations using the adapted reader.

For Raster/Capella, a future Spectra adapter can call `datasets()` and `read_dataset()` directly.
Capella currently exposes one measurement array; the contract does not assume
that all future files contain a single two-dimensional image.

## Data and ownership

Readers own their source file handles. Use a context manager or `close()`.
Selections use original source indices and positive strides. GDAL may decode a
whole compressed tile internally even for a smaller requested window; "bounded"
does not mean that every codec reads individual pixels from disk. The returned
array is allocated for the requested selection, so asking for the full dataset
can still require substantial memory.

Reader methods do not apply display color maps or infer missing calibration.
Metadata dictionaries may contain Rasterio objects in the raw profile; a host's
serialization adapter must convert them for its transport. The Nova provider
uses its existing metadata document formatter.

Existing source crop writers are shared where they have no application
dependencies. General conversion writers and cancellation/progress protocols
remain future capabilities. SAR image formation stays in the processing plugin rather
than being folded into this I/O repository.
