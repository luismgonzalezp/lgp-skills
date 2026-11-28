import json, os, sys, urllib.request

url = os.environ['SLACK_WEBHOOK_URL']
assert url.startswith('https://hooks.slack.com/services/')
req = urllib.request.Request(url, data=json.dumps({'text': sys.argv[1]}).encode(), headers={'Content-Type': 'application/json'})
urllib.request.urlopen(req)
print('Sent.')
