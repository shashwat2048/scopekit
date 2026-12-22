"""Small, optional UI signals. The local router does not execute third-party code."""
import json
import re
from pathlib import Path

from . import nav

RECIPES = {
    "astryx": r"astryx(?:design)?",
    "shadcn": r"shadcn|shancn",
    "hairline": r"hairline(?!\s+(?:borders?|dividers?|strokes?|lines?|rules?|separators?|spacing))",
}
TOOLS = {
    "gsap": "GSAP", "tegaki": "Tegaki", "three.js": "Three.js",
    "impeccable": "Impeccable", "css-doodle": "css-doodle", "liquid glass":"Liquid Glass",
    "ascii.rest":"ascii.rest", "scrolltide":"Scrolltide AI Studio", "pixelcore":"Pixelcore",
    "spectral.js":"Spectral.js", "antialgorithm":"Antialgorithm", "looseleaf":"Looseleaf",
    "maptoposter":"MapToPoster", "glsl studies":"GLSL Studies", "cloud lab":"Cloud Lab",
    "canvas ui":"Canvas UI", "dimensional drawing":"Dimensional Drawing",
    "ply2d":"Sprite stacking / ply2d", "ui unslop":"UI Unslop",
    "anatomy illustration":"Anatomy", "visualize skill":"Visualize",
}

def named_tools(task):
    text = task.casefold()
    for pattern,canonical in ((r"\bcloudlab\b","cloud lab"),(r"\bliquid-glass\b","liquid glass"),
                              (r"\bvisulaize\b","visualize"),(r"\bsprite[ -]stacking\b","ply2d")):
        text = re.sub(pattern,canonical,text)
    if re.search(r'\b(?:css|thin|one.pixel|1px|subpixel) hairline\b',text):
        text = re.sub(r"\bhairline\b","",text)
    names = [k for k,pattern in RECIPES.items() if re.search(r"\b(?:"+pattern+r")\b",text)]
    extra = [v for k,v in TOOLS.items() if re.search(r"\b"+re.escape(k)+r"\b",text)]
    return names,extra

def signals(task):
    recipes,extra=named_tools(task)
    figma=bool(re.search(r'\bfigma\b',task))
    site=bool(re.search(r'\b(?:home\s?page|portfolio|websites?|web\s?pages?|landing pages?|checkout|storefront|design systems?|front[ -]?end|fe|dialogs?|dropdowns?|combobox(?:es)?|data tables?|dividers?|borders?|headers?|footers?|heroes|hero|modals?|date picker|tooltips?|sidebars?|css|pricing page|nav bar|wireframes?|mockups?|figma|favicon|tailwindcss|ux|ui|\.?tsx|\.?html)\b', task))
    return recipes,extra,figma,site or bool(recipes or extra)

def package_evidence(target, paths):
    """Check only the package containing the first UI file. Never print raw config values."""
    if not (target/".git").exists() or not paths:
        return [], []
    relative=next((p for p in paths if re.search(r'\.(?:[cm]?[jt]sx?|s?css|vue|svelte|html)$',str(p),re.I)),paths[0])
    hint=Path(str(relative).replace("\\","/"))
    if not hint.parts or not nav.wanted(str(hint)) or hint.is_absolute() or '..' in hint.parts:
        return [], []
    if not nav.enter(target) or nav.ROOT!=target:
        return [], []
    names=nav.inventory()[0]
    if hint.as_posix() not in names and (hint.exists() or hint.is_symlink()):
        return [], []
    def config(path):
        key=path.as_posix()
        if key not in names: return {}
        try:
            data=json.loads(nav.safe_read(key))
            return data if isinstance(data,dict) else {}
        except (ValueError,OSError,RecursionError): return {}
    found=[]
    evidence=[]
    for root in hint.parents:
        manifest=root/'package.json'
        spec=root/'components.json'
        if manifest.as_posix() not in names and spec.as_posix() not in names:
            if manifest.exists() or spec.exists(): break
            continue
        fields=config(manifest)
        deps=set()
        for key in ('dependencies','devDependencies','peerDependencies'):
            if isinstance(fields.get(key),dict):
                deps.update(fields[key])
        if '@astryxdesign/core' in deps:
            found.append('astryx')
            evidence.append(f"{manifest.as_posix()} declares @astryxdesign/core")
        info=config(spec)
        if 'shadcn' in deps or (isinstance(info.get("aliases"),dict) and
           ('style' in info or 'ui.shadcn.com' in str(info.get('$schema','')))):
            found.append('shadcn')
            evidence.append(f"shadcn hints near {root.as_posix()}")
        if '@lucasmarkes/hairline' in deps:
            evidence.append(f"{manifest.as_posix()} declares Hairline, optional for figures")
        break
    return found,evidence

def local_guides(result, target, paths, names):
    if not paths or result['mode']=='quick' or 'ss-frontend' not in names:
        return
    if not set(result['skills']).intersection({'designer','ss-frontend','ui-review','design-library','ss-fullstack'}):
        return
    try:
        found,evidence=package_evidence(target, paths)
    except (OSError,ValueError,RuntimeError):
        result['reasons'].append('local UI evidence unavailable')
        return
    result['reasons'].extend(evidence)
    if len(found)>1 or (found and set(result['guides']) & ({'shadcn','astryx'} - set(found))):
        result['checks'].append('Multiple UI systems. Check the owning screen and its imports before mixing libraries.')
    if len(found)==1 and not set(result['guides']).intersection({'astryx','shadcn'}):
        result['guides'].append(found[0])
