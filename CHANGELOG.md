# Changelog

Package versions follow the upstream Zvec release they ship.

## 0.9.0

- Native libraries are the prebuilt archives from Zvec v0.9.0 (was v0.8.1)
- New platforms: `win-arm64`, `osx-x64`, `linux-musl-x64`, `linux-musl-arm64`. Upstream's `android-arm64` and `ios` builds are not packed: .NET mobile apps need workload-specific native packaging that this package doesn't do yet
- No C API changes in v0.9.0 (same exported functions as v0.8.1), so no binding changes and no public API changes
- Docs: the `code` FTS token filter (splits identifiers like `getUserName` or `user_id`) and the new HNSW query `ef` default

Upstream changes worth knowing about:

- The default HNSW search `ef` went from 40 to 300: better recall, slower queries. `VectorQuery.WithEf(40)` gets the old behaviour back
- Full-text indexes using the `jieba` tokenizer should be rebuilt (`DropIndex` + `CreateFtsIndex`), whitespace matching changed
- Faster filtered search and read-only queries, lower build memory; full notes: https://github.com/alibaba/zvec/releases/tag/v0.9.0

Collections written by 0.8.1 open and work on 0.9.0 without changes (tested: vector search, filters, fetch, full-text search, new writes).

## 0.8.1

- Native libraries from Zvec v0.8.1 (was v0.5.1), downloaded from the upstream release instead of built here
- Hybrid search: keyword sub-queries next to vector sub-queries in one `MultiQuery`
- Full-text fields with tokenizer options, and full-text indexes on existing columns
- Grouped search (`GroupByQuery`), full scan (`Scan`), `DeleteByFilter`, `GetStats`, read-only open, search-time `ef`
- Linux arm64 support
- `Zvec.Native` is published, so `Zvec` restores from nuget.org on its own. 0.5.0 depended on a `Zvec.Native` that was never pushed
- Full-text indexes from 0.5.x need a one-time rebuild, see the README

## 0.5.0

- Zvec v0.5.x API: multi-query reranking, sparse vectors, FTS
