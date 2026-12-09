"""Materialize exact-source isolated QA sites and immutable original film inputs."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile
from dom import patch_dom

FROZEN = {
    "index.html": "285da99ac3a889b8bdfc5305bc8fee9a46ebb947",
    "tests/cinematic_browser.py": "844507c238889116a903c12d7b0bc813d3de6209",
    "scripts/render-cinematic.py": "d46620958fe5439d66c3019127d17cde069b88d2",
    "server.js": "c5f48bb5c64df129f6171f0b474e6a4354a3fa04",
}
INPUTS = {
    "dry": ("46930010745", "156ce63ceaaeda256815f6a5fb42bb2d27c3a54f",
            "5de573f5c63ca16c95711b45d3f2d939c0aacfd49b7cde4ca193b4c5ec14036e",
            "7cf78b14478531245a4720cba52b09ff13f543eed0f1ec8019ac52b0c06306ec",
            "9abab9812fcb8bd7f3409566db49634890439132e8260736a54df28ddcad1ffa"),
    "edge": ("46947520449", "4dfc1001a3f321d1aeb31e9c736dbbdfa6a1a650",
             "218e7ce6ddde6e5646dee36cf2aee1be2161bcca3cb3ddaa9fd6fb8b83a2c42c",
             "880fef3c7640f35cdfc3e36fa01ae69741e1a635557f32f7ae3baf237f251a20",
             "4a83ccd4c5750abec52f5f80d3d5b397c530fddb1a714bc73a3369c1b990125a"),
}

def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check_frozen(root):
    for name, expected in FROZEN.items():
        if blob((root/name).read_bytes()) != expected:
            raise ValueError("Frozen source differs: " + name)

def materialize(root, site, mode):
    root, site = Path(root).resolve(), Path(site).resolve()
    check_frozen(root)
    if site == root or site.is_relative_to(root) or site.exists():
        raise ValueError("Expected new isolated path outside frozen source")
    if mode not in ("baseline", "dom-coalesced"):
        raise ValueError("Unsupported runtime mode")
    source = (root/"index.html").read_bytes()
    candidate = source if mode == "baseline" else patch_dom(source.decode("utf-8")).encode("utf-8")
    (site/"tests").mkdir(parents=True)
    (site/"index.html").write_bytes(candidate)
    for name in ("server.js", "tests/cinematic_browser.py"):
        shutil.copyfile(root/name, site/name)
    check_frozen(root)
    return {"mode":mode,"servedIndexSha256":sha(candidate),"servedIndexBlob":blob(candidate),
            "harnessBlob":blob((site/"tests/cinematic_browser.py").read_bytes())}

def extract_originals(archives, destination, role):
    run, commit, archive_sha, landscape_sha, portrait_sha = INPUTS[role]
    archive = Path(archives)/f"axe-original-{role}-{run}.zip"
    data = archive.read_bytes()
    if sha(data) != archive_sha:
        raise ValueError("Original archive SHA-256 mismatch")
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        expected_names = {"film-evidence.json", "landscape.mp4", "portrait.mp4"}
        if len(z.namelist()) != 3 or set(z.namelist()) != expected_names:
            raise ValueError("Unexpected archive entries")
        manifest = json.loads(z.read("film-evidence.json"))
        if manifest["commit"] != commit or manifest["approved"] is not False or len(manifest["films"]) != 2:
            raise ValueError("Original manifest mismatch")
        for name, expected, size in (("landscape.mp4", landscape_sha, (384,216)), ("portrait.mp4", portrait_sha, (216,384))):
            item = next(x for x in manifest["films"] if x["file"] == name)
            film = z.read(name)
            if (sha(film) != expected or item["sha256"] != expected or item["bytes"] != len(film)
                or item["approved"] is not False or item["fps"] != 12 or item["frames"] != 140
                or (item["width"],item["height"]) != size):
                raise ValueError("Original film mismatch: " + name)
            (destination/name).write_bytes(film)
        (destination/"film-evidence.json").write_bytes(z.read("film-evidence.json"))
    return {"run":run,"commit":commit,"archiveSha256":archive_sha,"landscapeSha256":landscape_sha,"portraitSha256":portrait_sha}
