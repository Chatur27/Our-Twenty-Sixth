"""P9 objective comparison of immutable original draft frames (not acceptance)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from PIL import Image
from io import BytesIO

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'runtime-lock'))
from materialize import extract_originals

def main():
    result={'scope':'decoded RGB luma proxy across whole frame; not product ROI or artistic score',
            'timestampsSeconds':[0,2,4,6,8,10,11.5],'films':{},'releaseApproved':False}
    with tempfile.TemporaryDirectory(prefix='axe-p9-') as tmp:
        tmp=Path(tmp)
        for role in ('dry','edge'):
            hashes=extract_originals(HERE.parent/'runtime-lock'/'originals',tmp/role,role)
            for orientation in ('landscape','portrait'):
                rows=[]
                for t in result['timestampsSeconds']:
                    png=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',
                        str(tmp/role/(orientation+'.mp4')),'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
                    with Image.open(BytesIO(png)) as im:
                        h=im.convert('L').histogram()
                        n=sum(h)
                        rows.append({'seconds':t,'meanLuma':round(sum(i*v for i,v in enumerate(h))/n,2),
                            'nearBlackPercent':round(100*sum(h[:16])/n,3),
                            'nearWhitePercent':round(100*sum(h[240:])/n,3)})
                result['films'][role+'-'+orientation]={'sha256':hashes[orientation+'Sha256'],'samples':rows}
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    main()
