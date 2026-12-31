# Complete archive, folder layout and restoration

## What is preserved

The source archive is `AETHER_COMPLETE_RESEARCH_WITH_LATEST_WORK_20261207.zip`, exactly 773,419,998 bytes. Its SHA-256 is:

```text
55144137216f03688def2a826aa4c62857d4497e210fb2bbee58caba3b17bf10
```

All 11,270 members are represented in `archive/FILE_MAP.json`. The source ZIP remains unchanged on the owner's machine. No algorithm or experiment output was rewritten for publication.

## Two useful representations

![Archive preservation and restoration](../assets/archive-restoration.svg)

<details>
<summary>Editable Mermaid diagram source</summary>

```text
flowchart LR
    O[Original complete ZIP] --> B[Browseable project/ tree]
    O --> P[Release ZIP parts]
    B --> M[FILE_MAP.json + exact chunks]
    M --> F[Restore original member bytes]
    P --> V[Verify assets and segments]
    V --> Z[Rebuild original ZIP]
    Z --> H[Verify original SHA-256]
    H --> E[Optional full extraction]
```

</details>

### Browseable tree

- Ordinary original members appear under `project/` with their original relative paths.
- An embedded `.git` directory becomes `_git_history`. Git does not permit storing nested `.git` paths as ordinary tracked archival data. This is a reversible storage adaptation, not a scientific source change.
- Members larger than 40 MiB have an explicit `.ARCHIVE_POINTER.json` at their mapped location and exact segments under `archive/chunks/`.
- The complete original ZIP manifest is retained; the publication file map additionally hashes that manifest itself.

To reconstruct member files into a fresh directory:

```bash
python tools/restore_snapshot.py --output-dir /path/to/new/restored-project
```

Embedded Git metadata is omitted by default. Add `--include-git-history` if you explicitly want the original historical `.git` folders restored as well. Do not use those restored repositories to replace the new publication repository.

### Complete-archive release parts

Each `AETHER_COMPLETE_ARCHIVE_PART_XX.zip` is a valid ZIP containing one numbered segment of the original ZIP plus a short note. Download **all** parts and `RELEASE_PARTS.json` from the release. A single part cannot restore the full project.

The optional helper `python tools/download_archive_parts.py --output-dir downloaded-archive` fetches all parts from the fixed public release and checks their hashes. It skips already verified files and refuses to overwrite conflicting files.

```bash
python tools/restore_complete_archive.py --parts-dir /path/to/downloads --output-dir /path/to/new/output
```

Add `--extract` to extract after byte-exact verification. The script refuses an existing output file and rejects unsafe archive member paths. Use a new empty destination, and allow enough disk space for the complete archive plus expanded historical contents.

## Windows checkout

The original nested evidence trees contain paths longer than Windows Git's default handling permits. Clone with a repository-local setting that takes effect before checkout:

```sh
git clone --config core.longpaths=true https://github.com/Kratos00711/aether-research.git
```

For an existing clone, run `git config core.longpaths true` inside that clone. This changes only that repository, not the global Git configuration. Without the setting, Git may report `Filename too long` or show deep files as deleted even when another long-path-aware tool can read them. Enable the setting before diagnosing missing files. If a previous checkout actually failed, preserve any local work and use a fresh clone with the command above.

Prefer a short checkout/output path on Windows. The provided Python restoration helpers are preferable to an archive viewer that cannot handle the preserved deep paths. See the official [Git clone configuration option](https://git-scm.com/docs/git-clone).

## Why large assets are split

GitHub blocks ordinary Git files above its size limit. Smaller tracked chunks preserve all oversized snapshot objects, while release assets provide convenient complete-archive downloads. This avoids requiring a paid Git LFS storage configuration. See [GitHub's large-file documentation](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

The retained snapshot contains nested historical ZIPs and duplicated evidence trees. Its aggregate uncompressed bytes therefore exceed the unique scientific content size; this is intentional archival preservation.
