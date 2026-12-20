# stanfordnlp/imdb files and sizes

Command:

```bash
hf datasets ls stanfordnlp/imdb -R --human-readable
```

Result (exit code 0):

```text
Jan 04 12:09  plain_text/
      1.2 KB         Jan 25 15:34  .gitattributes
      7.8 KB         Jan 04 12:09  README.md
     20.5 MB         Jan 04 12:09  plain_text/test-00000-of-00001.parquet
     21.0 MB         Jan 04 12:09  plain_text/train-00000-of-00001.parquet
     42.0 MB         Jan 04 12:09  plain_text/unsupervised-00000-of-00001.parquet
```

Exact byte sizes from `hf datasets ls stanfordnlp/imdb -R --format json`:

| Path | Size (bytes) |
| --- | ---: |
| .gitattributes | 1174 |
| README.md | 7809 |
| plain_text/test-00000-of-00001.parquet | 20470363 |
| plain_text/train-00000-of-00001.parquet | 20979968 |
| plain_text/unsupervised-00000-of-00001.parquet | 41996509 |

No files were downloaded.
