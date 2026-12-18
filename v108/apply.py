from pathlib import Path
import runpy
for n in ('01','02','03'):
    runpy.run_path(str(Path('v108')/(n+'.py')),run_name='__main__')
