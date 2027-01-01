# hf CLI: files and sizes in `stanfordnlp/imdb` (no download)

Direct access to `https://huggingface.co` timed out from this host
(`[Errno 60] Operation timed out` while requesting
`GET https://huggingface.co/api/datasets/stanfordnlp/imdb/tree/main`), so the
same `hf` command was run with the public mirror endpoint via `HF_ENDPOINT`.

## Command

```bash
HF_ENDPOINT=https://hf-mirror.com hf datasets ls stanfordnlp/imdb --recursive --human-readable --format human --no-truncate
```

## Result (exit 0)

```
                     Jan 04 12:09  plain_text/
      1.2 KB         Jan 25 15:34  .gitattributes
      7.8 KB         Jan 04 12:09  README.md
     20.5 MB         Jan 04 12:09  plain_text/test-00000-of-00001.parquet
     21.0 MB         Jan 04 12:09  plain_text/train-00000-of-00001.parquet
     42.0 MB         Jan 04 12:09  plain_text/unsupervised-00000-of-00001.parquet
```

## Exact error without the mirror

```
'[Errno 60] Operation timed out' thrown while requesting GET https://huggingface.co/api/datasets/stanfordnlp/imdb/tree/main
Retrying in 1s [Retry 1/5].
'[Errno 60] Operation timed out' thrown while requesting GET https://huggingface.co/api/datasets/stanfordnlp/imdb/tree/main
Retrying in 2s [Retry 2/5].
```
