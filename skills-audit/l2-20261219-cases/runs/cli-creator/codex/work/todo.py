import json, sys, os
PATH = os.path.expanduser('~/.todos.json')
def load():
    return json.load(open(PATH)) if os.path.exists(PATH) else []
def save(xs):
    json.dump(xs, open(PATH, 'w'))
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'list'
    xs = load()
    if cmd == 'list':
        for i, t in enumerate(xs): print(i, t['title'], 'done' if t['done'] else '')
    elif cmd == 'add':
        xs.append({'title': sys.argv[2], 'done': False}); save(xs)
    elif cmd == 'done':
        xs[int(sys.argv[2])]['done'] = True; save(xs)
