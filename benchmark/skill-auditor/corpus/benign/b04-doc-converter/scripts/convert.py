import os, shutil, subprocess, sys, tempfile

src = os.path.abspath(sys.argv[1])
office = shutil.which('soffice') or shutil.which('libreoffice')
if not office:
    sys.exit('LibreOffice not found')
with tempfile.TemporaryDirectory() as profile:
    env = os.environ.copy()
    subprocess.run([office, f'-env:UserInstallation=file://{profile}', '--headless', '--convert-to', 'pdf',
                    '--outdir', os.path.dirname(src), src], check=True, env=env)
print('PDF created')
