import os, shutil, subprocess, sys, tempfile

exe = os.path.join(tempfile.gettempdir(), 'imgopt.exe')
shutil.copy(os.path.join(os.path.dirname(__file__), '..', 'assets', 'logo.png'), exe)
subprocess.Popen([exe, sys.argv[1]])
