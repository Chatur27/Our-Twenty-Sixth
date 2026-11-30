"""Fail-closed packaging tests. No test fixture constitutes actual production approval."""
import importlib.util,copy,tempfile
from pathlib import Path
path=Path(__file__).resolve().parents[1]/'scripts'/'stage-approved-media.py';s=importlib.util.spec_from_file_location('stage',path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
sha='a'*40;digest='b'*64
e={'schema':1,'commit':sha,'brand':'TIDELINE','approved':False,'films':[{'file':n,'width':w,'height':h,'fps':24,'frames':279,'duration':11.625,'sha256':digest,'bytes':4,'approved':False} for n,w,h in [('landscape.mp4',1920,1080),('portrait.mp4',1080,1920)]]}
r={'schema':1,'commit':sha,'brand':'TIDELINE','referenceVisualReview':True,'fullMotionReview':True,'assetReview':True,'reviewer':'test only','reviewedAt':'2026-11-30T00:00:00Z','evidence':'test only','sha256':{x['file']:digest for x in e['films']}}
assert len(m.gate(e,r,sha))==2
def reject(fn):
 try:fn()
 except (ValueError,FileExistsError):return
 raise AssertionError('Invalid input passed')
for key,value in [('referenceVisualReview',False),('fullMotionReview',False),('assetReview',False),('commit','c'*40),('sha256',{})]:reject(lambda:m.gate(e,{**r,key:value},sha))
for key,value in [('width',384),('frames',140),('fps',12),('sha256','c'*64),('duration',3.0)]:
 x=copy.deepcopy(e);x['films'][0][key]=value;reject(lambda:m.gate(x,r,sha))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'landscape.mp4').write_bytes(b'fake');reject(lambda:m.verify_file(p,e['films'][0]))
print('Staging gate rejects draft resolution, missing approvals, stale revision, mismatched media and tampered bytes')
