import time

def fetch(url, attempts=3):
    for i in range(attempts):
        try:
            return http_get(url)
        except TimeoutError:
            time.sleep(2 ** i)
    raise
