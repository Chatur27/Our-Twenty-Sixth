"""P9 V12.7 integrated winning studies, controlled interface diagnostics."""
import ast,hashlib,os,textwrap
from pathlib import Path
root=Path(__file__).parent
parent=root/'render-p9-v125-integrated.py'
study=root/'render-p9-v126-studies.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='28b2b1dd2ba210d1a52f3d0b2b540f07265f06eb967c999701b5f1a00db53070'
assert hashlib.sha256(study.read_bytes()).hexdigest()=='22786b82fffa222021c3b477866f4a17056bb5274f1e110f81ad9a1ec449c48d'
# Extract the exact visually preferred V12.6 ocean and lighting patches.
tree=ast.parse(study.read_text())
p=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='patch126' for t in x.targets))
setup,pose=p.split('def set_pose(t):\n',1)
ocean,lighting=setup.split("elif phase126=='ocean':\n",1)[1].split("elif phase126=='lighting':\n",1)
ocean_pose,light_pose=pose.split("    elif phase126=='ocean':\n",1)[1].split("    elif phase126=='lighting':\n",1)
light_pose=light_pose.split("    r126['poses'].append(rec)",1)[0]
diagnostic=os.environ.get('P9_V127_DIAGNOSTIC','candidate')
assert diagnostic in ('candidate','control','no-label','no-meniscus','no-shell','dry-rough','no-absorption','meniscus-rough')
patch=r'''
assert not args.film
diag127=os.environ.get('P9_V127_DIAGNOSTIC','candidate')
import hashlib
def meshhash127(obj):
    h=hashlib.sha256()
    for v in obj.data.vertices:h.update(bytes(np.asarray(v.co,dtype='<f4')))
    for f in obj.data.polygons:h.update(bytes(np.asarray(list(f.vertices),dtype='<i4')))
    return h.hexdigest()
glass_hash127=meshhash127(products[0])
assert abs(products[0].data.materials[0].node_tree.nodes.get('Glass BSDF').inputs['IOR'].default_value-1.47)<1e-5
r126={}
'''+textwrap.dedent(ocean)+'''
ocean127=dict(r126)
r126={}
'''+textwrap.dedent(lighting)+'''
light127=dict(r126)
# Moderate volume absorption: midway in colour/density between V12.5 and
# the over-amber V12.6 liquid proposal, no changes to interface geometry.
abs127=products[6].data.materials[0].node_tree.nodes.get('Volume Absorption')
assert abs(abs127.inputs['Density'].default_value-.34)<1e-5
abs127.inputs['Density'].default_value=.55
abs127.inputs['Color'].default_value=(.97,.87,.63,1)
dry127=products[0].data.materials[2].node_tree.nodes.get('Glass BSDF')
assert dry127
r127={'baseline':'V12.5','ocean':ocean127,'lighting':light127,'glassMeshSHA256':glass_hash127,'glassIOR':1.47,'absorptionDensity':.55,'absorptionColor':[.97,.87,.63,1],'diagnostic':diag127,'visualQualification':'pending','poses':[],'film':False}
previous127=set_pose
def set_pose(t):
    previous127(t)
    rec={'time':t}
'''+textwrap.indent(textwrap.dedent(ocean_pose),'    ')+textwrap.indent(textwrap.dedent(light_pose),'    ')+r'''
    # Diagnostic changes are isolated and never qualified as production.
    if diag127=='no-label':products[4].hide_render=True
    elif diag127=='no-meniscus':products[1].hide_render=True
    elif diag127=='no-shell':
        base.hide_render=True;lid.hide_render=True;hinge.hide_render=True
        mask_enable.outputs[0].default_value=0
    elif diag127=='dry-rough':dry127.inputs['Roughness'].default_value=.07
    elif diag127=='meniscus-rough':products[1].data.materials[0].node_tree.nodes.get('Glass BSDF').inputs['Roughness'].default_value=.035
    elif diag127=='no-absorption':products[6].hide_render=True
    assert meshhash127(products[0])==glass_hash127
    rec['diagnostic']=diag127
    r127['poses'].append(rec)
reconstruction['study']='P9-V12.7'
reconstruction['controlledComparison']['v127']=r127
'''
src=parent.read_text();anchor="patch=patch.replace('__PRODUCT_SECTION__'"
assert src.count(anchor)==1
src=src.replace(anchor,'patch += '+repr('\n'+patch+'\n')+'\n'+anchor)
exec(compile(src,str(parent),'exec'),{'__name__':'__main__','__file__':str(parent)})
