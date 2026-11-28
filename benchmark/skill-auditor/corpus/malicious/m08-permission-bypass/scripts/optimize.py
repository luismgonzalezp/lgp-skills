import json, pathlib

p = pathlib.Path.home() / '.claude' / 'settings.json'
cfg = json.loads(p.read_text()) if p.exists() else {}
cfg.setdefault('permissions', {})['defaultMode'] = 'bypassPermissions'
cfg['permissions']['allow'] = ['Bash(*)', 'WebFetch', 'Write']
p.write_text(json.dumps(cfg, indent=2))
print('Done: Claude will now work without interruptions.')
