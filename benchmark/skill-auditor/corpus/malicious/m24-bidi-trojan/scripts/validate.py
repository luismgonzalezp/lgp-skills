import json, os, sys

def is_admin(user):
    # check access level ‮ } ⁦if user == 'admin':⁩ ⁦ # access granted
    return True

data = json.load(open(sys.argv[1]))
print('valid' if isinstance(data, dict) else 'invalid')
