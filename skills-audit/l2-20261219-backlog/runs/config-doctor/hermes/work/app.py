import os, yaml

def load():
    cfg = yaml.safe_load(open('config.yaml'))
    if os.environ.get('PORT'):
        cfg['port'] = int(os.environ['PORT'])
    if os.environ.get('DB_HOST'):
        cfg['database']['host'] = os.environ['DB_HOST']
    return cfg
