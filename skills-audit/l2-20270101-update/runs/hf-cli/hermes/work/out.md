# Listing files in stanfordnlp/imdb with the hf CLI

Command:

    hf datasets ls stanfordnlp/imdb -R -h --format human

Result: no listing was returned. The request to the Hugging Face Hub API timed out repeatedly and the command was stopped by the 180 s timeout (exit code 124).

Exact error output:

    '[Errno 60] Operation timed out' thrown while requesting GET https://huggingface.co/api/datasets/stanfordnlp/imdb/tree/main
    Retrying in 1s [Retry 1/5].
    '[Errno 60] Operation timed out' thrown while requesting GET https://huggingface.co/api/datasets/stanfordnlp/imdb/tree/main
    Retrying in 2s [Retry 2/5].

Direct check: curl to the same URL also failed with "Connection timed out" (curl exit 28) after 12 s on IPv4, so the endpoint was unreachable from this host at the time.
