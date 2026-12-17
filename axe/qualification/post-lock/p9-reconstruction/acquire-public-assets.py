"""Bounded public asset acquisition for isolated P9 CI. No account credentials."""
import hashlib,json,os,sys,time,urllib.parse,urllib.request, pathlib
P=pathlib.Path(sys.argv[1]);P.mkdir(parents=True,exist_ok=True)
UA="AXE-P9-Qualification/1.0 (public licensed asset research)"
def read(url,limit=12_000_000):
    req=urllib.request.Request(url,headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=65) as r:
        data=r.read(limit+1)
    if len(data)>limit:raise ValueError("Response exceeds bound")
    return data
def j(url):return json.loads(read(url))
def download(url,path,max_bytes,hosts):
    u=urllib.parse.urlparse(url)
    if u.scheme!="https" or u.hostname not in hosts:raise ValueError("Unexpected asset host")
    req=urllib.request.Request(url,headers={"User-Agent":UA})
    h=hashlib.sha256();md5=hashlib.md5();size=0
    with urllib.request.urlopen(req,timeout=90) as r,path.open("wb") as f:
        if urllib.parse.urlparse(r.geturl()).hostname not in hosts:raise ValueError("Unexpected redirect host")
        while True:
            data=r.read(1<<20)
            if not data:break
            size+=len(data)
            if size>max_bytes:raise ValueError("Asset exceeds size bound")
            f.write(data);h.update(data);md5.update(data)
    return {"path":path.name,"sha256":h.hexdigest(),"md5":md5.hexdigest(),"bytes":size,"url":url}
manifest={"schema":1,"licensePolicy":"explicit per-item CC0 only; no unauthenticated scraping of restricted download endpoints","hdr":None,"shellCandidates":[],"errors":[]}
try:
    files=j("https://api.polyhaven.com/files/qwantani_sunset_puresky")
    choice=files["hdri"]["2k"]["exr"]
    a=download(choice["url"],P/"qwantani_sunset_puresky_2k.exr",30_000_000,{"dl.polyhaven.org","dl.polyhaven.com","cdn.polyhaven.com"})
    if choice.get("md5") and choice["md5"]!=a["md5"]:raise ValueError("HDR checksum mismatch")
    if choice.get("size") and choice["size"]!=a["bytes"]:raise ValueError("HDR size mismatch")
    a.update(license="CC0",source="https://polyhaven.com/a/qwantani_sunset_puresky",photography="Greg Zaal",processing="Jarod Guest",type="photographic sky-only HDRI")
    manifest["hdr"]=a
except Exception as e:manifest["errors"].append("HDR: "+str(e))
# Search the CC0 Smithsonian scan metadata catalog (no 22 GB mesh download).
rows={}
for tab in ["hugging-3d/smithsonian-open-access-3d","suvadityamuk/smithsonian-open-access-3d"]:
    for query in ["Pectinidae","scallop","Pecten","Argopecten"]:
        try:
            params=urllib.parse.urlencode({"dataset":tab,"config":"metadata","split":"train","query":query,"length":40})
            data=j("https://datasets-server.huggingface.co/search?"+params)
            for entry in data.get("rows",[]):
                r=entry["row"];rows[r["package_id"]]=r
        except Exception as e:manifest["errors"].append("Catalog "+tab+" "+query+": "+str(e))
    if rows:break
def eligible(r):
    fields=" ".join(str(r.get(k,"")) for k in ("title","package_title","scientific_name","tax_family")).lower()
    return (r.get("media_usage_access")=="CC0" and str(r.get("license","")).upper().startswith("CC0") and
        any(x in fields for x in ("pectinidae","scallop","pecten","argopecten","mimachlamys")) and
        not any(x in " ".join(str(r.get(k,"")) for k in ("title","package_title","topic","data_source")).lower() for x in ("fossil","paleontolog")) and
        urllib.parse.urlparse(r.get("mesh_url","")).hostname=="3d-api.si.edu")
candidates=[r for r in rows.values() if eligible(r)]
candidates.sort(key=lambda r:(bool(r.get("draco_compressed")), -int(r.get("faces") or 0)))
manifest["catalogCandidates"]=[{k:r.get(k) for k in ("package_id","title","scientific_name","media_usage_access","record_link","mesh_url","faces","vertices","gltf_textures","draco_compressed")} for r in candidates]
for i,r in enumerate(candidates[:3]):
    try:
        path=P/f"shell-scan-{i+1}.glb"; a=download(r["mesh_url"],path,50_000_000,{"3d-api.si.edu"})
        if path.read_bytes()[:4]!=b"glTF":raise ValueError("Not a GLB")
        if r.get("mesh_sha256") and r["mesh_sha256"]!=a["sha256"]:raise ValueError("Scan checksum mismatch")
        a.update({k:r.get(k) for k in ("package_id","title","scientific_name","record_link","license","media_usage_access","data_source","faces","vertices","gltf_textures","draco_compressed")})
        manifest["shellCandidates"].append(a)
    except Exception as e:manifest["errors"].append("Shell download: "+str(e))
(P/"asset-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print(json.dumps(manifest,indent=2))
