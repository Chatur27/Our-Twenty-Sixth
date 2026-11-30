"""Convert an authored glTF/GLB into an UNAPPROVED AXE six-role geometry pack.
Requires trimesh and numpy. Mesh transforms baked into local vertices. Materials/animations not imported.
Artist must align every named mesh to AXE's canonical Y-up/+Z-forward role origins and run collision QA.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np,trimesh
p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output',required=True);p.add_argument('--source',required=True);a=p.parse_args();path=Path(a.input);assert path.suffix.lower() in ('.gltf','.glb');scene=trimesh.load(path,force='scene',process=False);roles={'shell','hinge','glass','neck','cap','label','shellLOD'};meshes={}
for node in scene.graph.nodes_geometry:
 transform,name=scene.graph[node];role=node if node in roles else name
 if role not in roles:raise ValueError(f'Unrecognized role: {node} ({name})')
 if role in meshes:raise ValueError(f'Duplicate role: {role}')
 mesh=scene.geometry[name].copy();mesh.apply_transform(transform);mesh.remove_unreferenced_vertices();verts=np.asarray(mesh.vertices);norms=np.asarray(mesh.vertex_normals);idx=np.asarray(mesh.faces)
 if not(3<=len(verts)<=65535 and idx.ndim==2 and idx.shape[1]==3 and idx.size<=600000 and np.isfinite(verts).all() and np.isfinite(norms).all() and np.max(np.abs(verts))<10 and np.all(np.abs(np.linalg.norm(norms,axis=1)-1)<.025)):raise ValueError(f'Invalid geometry {role}')
 meshes[role]={'positions':verts.astype(np.float32).ravel().tolist(),'normals':norms.astype(np.float32).ravel().tolist(),'indices':idx.ravel().tolist()}
if not roles-{'shellLOD'}<=meshes.keys():raise ValueError('Required roles missing: '+str(roles-{'shellLOD'}-meshes.keys()))
pack={'schema':1,'coordinateSystem':'Y-up+Z-forward','approved':False,'source':a.source,'sourceSHA256':hashlib.sha256(path.read_bytes()).hexdigest(),'meshes':meshes};Path(a.output).write_text(json.dumps(pack,separators=(',',':')));print('Imported',len(meshes),'roles; approval remains false')
