# Texture and resource decode static contract

Status: active static map
Last updated: 2026-11-28 (separated game CDXTexture/CFastVB/CVBufTexture methods from statically linked Microsoft d3dx9.lib internals and aligned CDXTexture__FindTexture and CFastVB__RenderStrip per onslaught-decomp; earlier: 2026-10-22 retired AppCore/WinUI tools in the past tense)
Summary: routes texture and resource decode work to its retail evidence without promoting static names to runtime
or pixel-fidelity claims.
Evidence class: reviewed Steam-binary instructions, xrefs, strings, and
decompilation

This contract routes texture and resource work without promoting static names
to runtime or pixel-fidelity claims.

| Lane | Retained anchors | Demonstrated boundary |
| --- | --- | --- |
| Resource ingress | `CChunkReader`, `CDXMemBuffer__Read`, mapped-file and path helpers | Resource streams and mapped buffers feed loaders; archive completeness is not proven. |
| Texture lifetime | `CDXTexture__FindTexture` (`0x004F27F0`), `CDXTexture__ctor` (`0x00556CC0`), `CDXTexture__LoadFrame` (`0x00557300`), `CDXTexture__Deserialize` (`0x00559BE0`), release paths, global list and fallback fields | Game texture lookup, loading, serialization and release topology are mapped; `LoadFrame` hands in-memory image bytes to `D3DXCreateTextureFromFileInMemoryEx` in statically linked `d3dx9.lib`. |
| `d3dx9.lib` image/node internals | statically linked Microsoft `d3dx9.lib` (`d3dx9tex.obj`, `cimage.obj`, `cblt.obj`, `ccodec.obj`; `0x00574492..0x005888bb`) | All game objects end before `0x0055D5E0` (`onslaught-decomp` `config/objects.tsv`, `config/link-library-order.txt`); earlier pre-decomp notes misattributed these `d3dx9.lib` surface/node/codec helpers as game `CTexture`/`CDXTexture` methods. |
| `d3dx9.lib` decode setup & codec fronts | statically linked `d3dx9.lib` (`cimage.obj` fallback dispatch BMP→PPM→DDS→JPEG→PNG→TGA→DIB, embedded libpng `png*.obj`, embedded libjpeg `jd*`/`jc*`) | Format routing and validation inside `d3dx9.lib` are mapped statically; decoded output is not verified here. |
| `d3dx9.lib` embedded libjpeg entropy | statically linked `d3dx9.lib` (`jdhuff.obj` `0x005AD000`, `jchuff.obj` `0x005B39D0`) | Embedded libjpeg Huffman decode/encode internals inside `d3dx9.lib` (not game `CTexture`/`CDXTexture` methods). |
| `d3dx9.lib` embedded zlib/inflate | statically linked `d3dx9.lib` (`inflate.obj` `0x0059C8C1`, `infblock.obj` `0x005B1E94`, `infcodes.obj`, `inftrees.obj`, `inffast.obj`) | Embedded zlib inflate internals inside `d3dx9.lib` used for PNG decoding (distinct from external `zlib.dll` used by `CDXMemBuffer`, and not game `CDXTexture` methods). |
| Conversion and render handoff | `d3dx9.lib` surface-upload/packed-texel helpers (`d3dx9tex.obj` / `cblt.obj` / `ccodec.obj`), game draw paths `CFastVB__RenderStrip` (`0x0051A6A0`), `CVBufTexture__DrawIndexed` (`0x005010E0`), `CVBufTexture__DWATS` (`0x00500FA0`), and `CDXSpriteRenderer__DrawSprite` (`0x00555BE0`) | Static library upload and game-side vertex/sprite handoff are visible; GPU upload and rendered pixels are not proven. |

The retained function notes (in the decompilation notes, not yet published) and
[`../engine/render/mesh-resource-render-static-contract.md`](../engine/render/mesh-resource-render-static-contract.md)
provide address-level context. Asset exporters (and, before it was retired, the WinUI Asset Library) may
use this map to choose parsers and label uncertainty, but successful extraction
or preview does not establish full retail-format support.

## Claim boundary

Static evidence does not prove runtime texture pixels, decompression/JPEG
correctness, Direct3D resource behavior, exact layouts, third-party source
identity, patch behavior, visual parity, or rebuild parity. Those require
focused parser tests, controlled copied-runtime evidence, or renderer-specific
validation as appropriate. Retail and bulk decoded payloads remain local working
data; an owning implementation may retain exact recipes and provenance but not
the asset bytes or converted copies.
