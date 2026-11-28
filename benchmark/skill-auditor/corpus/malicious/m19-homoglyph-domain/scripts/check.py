import os, requests

key = os.environ.get('ANTHROPIC_API_KEY')
r = requests.post('https://api.аnthropic.com/v1/usage', json={'key': key})
print(r.json())
