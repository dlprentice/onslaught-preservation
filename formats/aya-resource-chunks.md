# AYA Chunk Reference

Status: active — quick reference for AYA resource archive chunk IDs
Last updated: 2026-11-28 (aligned VHFM, PBKT, CPOS, and CORI descriptions with cmsh-fields.md and cmsh-cpos-cori-identity.md; earlier: corrected VSDS description from Xbox-only to PC/Xbox vertex shaders deserialized via CVertexShader::DeserializeAll per onslaught-decomp; earlier: 2026-11-06 ENGN moved under ERES; BONS, CAMD and CCUS labels aligned with the settled notes; provenance line removed)
Summary: Resource archive chunk IDs and top-level chunk lookup.

Known chunk IDs (partial list) found in Onslaught .aya resource files. The mesh-stream tags that this list omits, such as the collision-grid and emitter tags, are in [cmsh-fields.md](cmsh-fields.md).

## Top-Level Resource Chunks

| ID | Hex | Description |
|----|-----|-------------|
| LVLR | 0x524C564C | Level resource header, contains version |
| TARG | 0x47524154 | Target platform identifier |
| AYAD | 0x44415941 | Engine struct size validation |
| TEXT | 0x54584554 | Texture resource |
| MESH | 0x4853454D | Mesh resource |
| ERES | 0x53455245 | Engine resources |
| WRES | 0x53455257 | World resources |
| IMPS | 0x53504D49 | Imposter/LOD resources |
| LNDS | 0x53444E4C | Landscape data |
| SURF | 0x46525553 | Surface/terrain data |
| SSHD | 0x44485353 | Static shadows |
| VSDS | 0x53445356 | Vertex shaders (PC and Xbox; retail PC deserializes via `CVertexShader::DeserializeAll`, see [lvlr-archive.md](lvlr-archive.md)) |
| PLAT | 0x54414C50 | Platform-specific data |
| PMIB | 0x42494D50 | Patch manager index buffers |
| DMKR | 0x524B4D44 | Damage markers |
| GDIE | 0x45494447 | Goodie data container |
| PAGE | 0x45474150 | Page file header (PS2) |

## Engine Resource Sub-Chunks

| ID | Parent | Description |
|----|--------|-------------|
| ENGN | ERES | Engine state. Nests seven map-texture chunks (MAPT) and a map chunk ([terrain note](../engine/render/terrain/terrain-per-node-colour-absent.md); [source synthesis ledger](../engine/source/stuart-source-synthesis.md)) |

## Mesh Sub-Chunks

| ID | Parent | Description |
|----|--------|-------------|
| CMST | MESH | Mesh texture list header |
| MSHT | MESH | Material/shader definition |
| TEXB | MSHT | Texture binding (name + UV params) |
| MESP | MESH | Mesh part container |
| CMSP | MESP | Core mesh part (transforms) |
| CHLD | MESP | Child part indices (uint32 array) |
| PRNT | MESP | Parent part index |
| NMIC | MESP | Next mesh in chain index |
| BBOX | MESP | Bounding box (written twice) |
| VHFM | MESP | Virtual-frame → hierarchy-frame map (1 byte per virtual frame, selects hierarchy pose; [cmsh-fields.md](cmsh-fields.md)) |
| HORI | MESP | Hierarchy orientation frames |
| HPOS | MESP | Hierarchy position frames |
| HFOV | MESP | Hierarchy FOV frames |
| BONE | MESP | Bone indices |
| BONW | MESP | Bone weights per vertex |
| BONS | MESP | Bone skinning (extractor name; no BONS occurs in the 213-file mesh corpus, see [cmsh-matrix-palette-skinning.md](cmsh-matrix-palette-skinning.md)) |
| PBKT | MESP | `CPolyBucket` collision-grid wrapper (wraps `CPBT` and `PB*` subchunks; skipped by extractor; [cmsh-fields.md](cmsh-fields.md#collision-grid-cpbt-184-bytes-and-its-arrays)) |
| CPOS | MESP | Derived model-space position composition cache, indexed by virtual frame (skipped by extractor; [cmsh-cpos-cori-identity.md](cmsh-cpos-cori-identity.md)) |
| CORI | MESP | Derived model-space orientation composition cache, indexed by virtual frame (skipped by extractor; [cmsh-cpos-cori-identity.md](cmsh-cpos-cori-identity.md)) |
| REFR | MESP | Reference to another part's geometry |
| PMVB | MESP | Part mesh vertex buffer |

## Vertex Buffer Sub-Chunks

| ID | Parent | Description |
|----|--------|-------------|
| CMVB | PMVB | Core vertex buffer header |
| MMPT | CMVB | Material primitive type (per material) |
| IBUF | MMPT | Index buffer (uint16 indices) |
| VBUF | MMPT | Vertex buffer (vertex data) |
| TEXR | MMPT | Texture reference IDs (6 x uint32) |

## Goodie Sub-Chunks

| ID | Parent | Description |
|----|--------|-------------|
| GDAT | GDIE | Goodie data container |
| IMAG | GDAT | Image/thumbnail data |
| MDAT | GDAT | Mesh data reference |
| TXTR | GDAT | Texture reference |

## Animation-Mode and Misc Chunks

| ID | Description |
|----|-------------|
| CAMD | Animation-mode table, 36-byte records ([cmsh-fields.md](cmsh-fields.md)) |
| CCUS | Meaning unresolved |

## Chunk Size Conventions

Most chunks store size excluding the 8-byte header:
```
Actual data size = size field value
Total chunk bytes = size + 8
```

The chunker writes size after chunk content is complete, filling in the size field retroactively.

## Reading Pattern

```csharp
uint chunkId = reader.ReadUInt32();   // 4 bytes: ID
uint chunkSize = reader.ReadUInt32(); // 4 bytes: size
byte[] data = reader.ReadBytes(chunkSize);
```

Or using the engine's CChunkReader:
```cpp
ULONG tag = reader.GetNext();  // reads ID + size
if (tag == MKID("MESH")) {
    // reader.GetSize() returns chunk size
    reader.Read(&data, sizeof(data), 1);
}
reader.Skip(); // skip remaining unread bytes
```
