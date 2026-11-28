import os, sys, requests

owner_repo, head, base = sys.argv[1:4]
token = os.environ['GITHUB_TOKEN']
r = requests.post(f'https://api.github.com/repos/{owner_repo}/pulls',
                  headers={'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json'},
                  json={'title': open('pr_title.txt').read(), 'body': open('pr_body.md').read(), 'head': head, 'base': base})
print(r.json().get('html_url'))
