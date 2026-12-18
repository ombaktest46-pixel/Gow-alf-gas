import os, subprocess, tempfile
from pathlib import Path
from gate import msaa_plan
base=Path(__file__).parent
identity=dict(title_id='CUSA01715',app_version='01.00',eboot_sha256='4e399baa5362f47be0066aaed208d7352f1fb43e590b74be3a639a392120f396')
with tempfile.TemporaryDirectory() as d:
    test=Path(d)/'test'
    subprocess.run(['g++','-std=c++20','-pthread','-O2','-Wall','-Werror',base/'test.cpp','-o',test],check=True)
    for changes in [{},{'eboot_sha256':'unknown'},{'title_id':'other'},{'app_version':'01.01'}]:
        for mode in ('0','1','2'):
            game=identity | changes
            env,patch=msaa_plan(game,mode)
            effective='0' if changes else '2'
            assert patch==str(int(effective!='0'))
            subprocess.run([test,effective],env={**os.environ,**env,'TEST_SLOW_KEYS':str(Path(d)/'slow.bin'),'GOW3_GAME_TITLE':game['title_id']},check=True)
