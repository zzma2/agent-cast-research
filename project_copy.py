"""Read only approved Cage sources, run native CLIs in disposable copies and return reviewed diffs."""
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import unicodedata

import team
import native_workers

p = team.shared
# Memory safety for a single plugin process, independent of the context limit of either model.
MEMORY_BUDGET = 128 * 1024 * 1024
SUFFIXES = set("py pyi r jl m sh js jsx ts tsx c h cpp hpp go rs java swift sql md txt tex rst typ qmd rmd css html vue scss kt rb lua pl f90 cu cxx cc".split())
RESERVED = {"agents.md", "claude.md", "gemini.md", "writer.md", "progress.md", "decisions.md",
            "instructions.md", "copilot-instructions.md", "sitecustomize.py", "usercustomize.py"}
SKIP = {"__pycache__", "node_modules", "venv", "dist", "vendor", "build", "target",
        "credentials", "secrets", "private", "logs", "data", "datasets", "checkpoints"}
DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def valid_path(name, directory=False):
    parts=name.split("/")
    return (name == unicodedata.normalize("NFKC",name)
            and (directory or Path(name).suffix.lower()[1:] in SUFFIXES)
            and all(re.fullmatch(r"[\w][\w. -]*", s) and not s.endswith((" ", "."))
                    and s.casefold() not in RESERVED | SKIP for s in parts)
            and not re.search(r"(?i)(?:^|[/_. -])(?:credentials?|passwords?|secrets?|tokens?|id_rsa|private_key|auth)(?:$|[/_. -])", name))


def manifest(args, targets, clean):
    p.verify_name(args["project"])
    clean(args["project"],40)
    selections={}
    for target in targets:
        seen=set()
        items=args[target+"_files"]
        if not isinstance(items,list) or not items:
            raise ValueError()
        chosen={}
        for item in items:
            if not isinstance(item,str):
                raise ValueError()
            if item.endswith("/"):
                digest,name="tree",item
                if name!="./" and not valid_path(name[:-1],True):
                    raise ValueError()
            else:
                match=re.fullmatch(r"([0-9a-f]{64}|new)  (.+)",item)
                if not match or not valid_path(match[2]):
                    raise ValueError()
                digest,name=match.groups()
            clean(name,1024)
            key=name.rstrip("/").casefold()
            if key in seen:
                raise ValueError()
            seen.add(key)
            chosen[name]=digest
        if all(v=="new" for v in chosen.values()):
            raise ValueError()
        if ("." in seen and len(seen)>1) or any("/".join(k.split("/")[:i]) in seen
                for k in seen for i in range(1,len(k.split("/")))):
            raise ValueError()
        selections[target]=chosen
    return selections


def registered(name):
    """Match one exact Cage grant, never infer the active project or grant one."""
    groups = json.loads((p.PROFILE / "projects.json").read_text())["groups"]
    folder, = (Path(g["workspace"]) for g in groups if Path(g["workspace"]).name == name)
    if (not folder.is_absolute() or folder.resolve() != folder or not p.registered(folder)
            or not folder.is_dir() or folder.stat().st_uid != os.getuid()
            or folder.is_relative_to(Path.home()/".claude-cage")
            or Path.home().is_relative_to(folder) or folder == Path.home()/".claude-cage-downloads"
            or team.ROOT.is_relative_to(folder) or folder.is_relative_to(team.ROOT)):
        raise ValueError()
    if folder.parent == p.BASE and (p.statefile(name).exists() or (folder/"WRITER.md").exists() or p.cloud()):
        actual, d = p.load(name)
        if (actual != folder or d.get("registered") is not True or d["owner"] != "claude"
                or p.readfile(folder, "WRITER.md") != p.writer_text(d)):
            raise ValueError()
        if p.cloud():
            if not d.get("claimed"):
                raise ValueError()
            p.onedrive.ready(folder)
    elif (folder/"WRITER.md").exists() or (folder/"WRITER.md").is_symlink() or folder.parent == p.ROOT.parent/"共享项目":
        # Existing local projects remain available after optional sync is enabled.
        if folder.parent != p.ROOT.parent/"共享项目":
            raise ValueError()
        record = p.ROOT/"var/handoff"/(name+".json")
        if record.is_symlink():
            raise ValueError()
        d = json.loads(record.read_text())
        if (d.get("registered") is not True or d["owner"] != "claude"
                or d["identity"] != p.identity(folder) or p.readfile(folder, "WRITER.md") != p.writer_text(d)):
            raise ValueError()
    return folder


def selected_file(root, name, digest, clean, remaining):
    """Open beneath a pinned directory, rejecting links, special files and placeholders."""
    fd = os.dup(root)
    try:
        *parents, leaf = name.split("/")
        try:
            for part in parents:
                nxt = os.open(part, DIRECTORY, dir_fd=fd)
                os.close(fd)
                fd = nxt
            st = os.stat(leaf, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            if digest == "new":
                return None
            raise
        p.onedrive.local(st)
        if digest == "new" or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > remaining:
            raise ValueError()
        with os.fdopen(os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd), "rb") as f:
            now = os.fstat(f.fileno())
            if not os.path.samestat(st, now) or now.st_nlink != 1 or now.st_uid != os.getuid():
                raise ValueError()
            raw = f.read(remaining + 1)
    finally:
        os.close(fd)
    if len(raw) > remaining or (digest != "tree" and hashlib.sha256(raw).hexdigest() != digest):
        raise ValueError()
    text = raw.decode("utf-8")
    check_text(text, clean)
    return text


def check_text(text, clean):
    if "\r" in text.replace("\r\n", "") or "\x00" in text:
        raise ValueError()
    # Bound regex work on long machine-generated lines. Overlap catches split addresses.
    for offset in range(0,len(text),2048):
        chunk=text[offset:offset+2304]
        if chunk.strip():
            clean(chunk.replace("\r","\n"),2304)


def walk(fd, prefix="", *, output=False):
    for leaf in sorted(os.listdir(fd)):
        name=prefix+leaf
        st=os.stat(leaf,dir_fd=fd,follow_symlinks=False)
        if stat.S_ISLNK(st.st_mode) or not (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)):
            raise ValueError("link")
        if leaf=="__pycache__" or leaf in (".pytest_cache",".DS_Store"):
            continue
        if not valid_path(name,stat.S_ISDIR(st.st_mode)):
            if output:
                raise ValueError("unexpected output")
            continue
        p.onedrive.local(st)
        if stat.S_ISDIR(st.st_mode):
            child=os.open(leaf,DIRECTORY,dir_fd=fd)
            try:
                yield from walk(child,name+"/",output=output)
            finally:
                os.close(child)
        else:
            yield name


def expand(root,scope):
    if scope=="./":
        yield from walk(root)
        return
    fd=os.dup(root)
    try:
        for part in scope[:-1].split("/"):
            child=os.open(part,DIRECTORY,dir_fd=fd)
            os.close(fd)
            fd=child
        yield from walk(fd,scope)
    finally:
        os.close(fd)


def digest(files):
    h=hashlib.sha256()
    for key,text in sorted(files.items()):
        h.update(key.encode()+b"\0")
        h.update(b"-" if text is None else hashlib.sha256(text.encode()).digest())
    return h.hexdigest()


def snapshot(args,targets,clean,expected=None):
    selections=manifest(args,targets,clean)
    folder=registered(args["project"])
    fd=os.open(folder,DIRECTORY)
    try:
        st=os.fstat(fd)
        if st.st_uid!=os.getuid():
            raise ValueError()
        remaining=MEMORY_BUDGET
        files={}
        # Read each common file once. Every recipient gets the same immutable baseline.
        shared={}
        trees={}
        for member,items in selections.items():
            group=files[member]={}
            for scope,version in items.items():
                if version=="tree" and scope not in trees:
                    trees[scope]=tuple(expand(fd,scope))
                for name in (trees[scope] if version=="tree" else [scope]):
                    key=name.casefold()
                    if key in shared:
                        prior,value=shared[key]
                        if prior!=name or name in group or (value is None)!=(version=="new"):
                            raise ValueError("ambiguous selection")
                        if version not in ("tree","new") and hashlib.sha256(value.encode()).hexdigest()!=version:
                            raise ValueError("digest mismatch")
                    else:
                        clean(name,1024)
                        value=selected_file(fd,name,version,clean,remaining)
                        remaining-=len((value or "").encode())
                        shared[key]=(name,value)
                    group[name]=value
            if not any(v is not None for v in group.values()):
                raise ValueError("no source")
        identity=(folder,st.st_dev,st.st_ino,{k:digest(v) for k,v in files.items()})
        if expected is not None and identity!=expected:
            raise ValueError("base changed")
        return identity,files
    finally:
        os.close(fd)


def permitted(name, scopes):
    return any(s=="./" or (name.startswith(s) if s.endswith("/") else name==s) for s in scopes)


def collect(tree,identity,originals,scopes,clean):
    fd=os.open(tree,DIRECTORY)
    try:
        st=os.fstat(fd)
        if (st.st_dev,st.st_ino)!=identity:
            raise ValueError()
        remaining=MEMORY_BUDGET
        updates={}
        missing={k for k,v in originals.items() if v is not None}
        for name in walk(fd,output=True):
            if not permitted(name,scopes):
                raise ValueError("outside assignment")
            clean(name,1024)
            value=selected_file(fd,name,"tree",clean,remaining)
            remaining-=len(value.encode())
            missing.discard(name)
            if originals.get(name)!=value:
                if not value.strip():
                    raise ValueError()
                updates[name]=value
        if missing:
            raise ValueError("deletion")
        return updates
    finally:
        os.close(fd)


def differences(originals, updates):
    output = []
    for name, text in updates.items():
        before = originals.get(name)
        if text == before:
            continue
        lines = difflib.unified_diff((before or "").splitlines(True), text.splitlines(True),
                                     "a/"+name if before is not None else "/dev/null", "b/"+name, n=2)
        for line in lines:
            output.append(line if line.endswith("\n") else line+"\n\\ No newline at end of file\n")
    diff = "".join(output)
    if len(diff.encode()) > MEMORY_BUDGET:
        raise ValueError()
    return diff


def edit(workspace,member,task,brief,files,clean,scopes,readonly=False,deep=False):
    """The provider works on real files. The coordinator never writes the original."""
    with tempfile.TemporaryDirectory(dir=workspace) as tmp:
        tree=Path(tmp)/"workspace"
        tree.mkdir(mode=0o700)
        st=tree.stat()
        for name,text in files.items():
            f=tree/name
            f.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            if text is not None:
                with f.open("xb") as stream:
                    stream.write(text.encode())
        session,report,commands=native_workers.launch(member,tree,task,brief,scopes,clean,readonly,deep)
        if not isinstance(session,str) or not re.fullmatch(r"[\w-]{1,96}",session):
            session=None
        team.save(workspace/(member+".json"),{"session":session})
        updates=collect(tree,(st.st_dev,st.st_ino),files,scopes,clean)
        if readonly:
            if updates:
                raise ValueError("read-only review wrote files")
            return {"report":report}
        diff=differences(files,updates)
        check_text(diff,clean)
        if not updates:
            report="副本未修改，无可合并的差异。助手自述："+report
        # Compare actual output files locally, never a provider's own list of edits.
        hashes={name:hashlib.sha256(text.encode()).digest() for name,text in updates.items()}
        answer={"diff":diff,"changed":len(updates),"report":report,"_hashes":hashes}
        if commands is not None:
            answer["commands"]=commands
        return answer

def fingerprints(files):
    """Keep digests, not old documents. Fall back to file granularity for large inputs."""
    snapshot={}
    budget=32768
    for name,body in files.items():
        if body is None:
            continue
        raw=body.encode()
        lines=None
        if len(raw)<=512*1024 and raw.count(b"\n")<min(budget,8192):
            lines=tuple(hashlib.sha256(line).digest()[:16] for line in raw.splitlines(True))
            budget-=len(lines)
        snapshot[name]=(hashlib.sha256(raw).digest(),lines)
    return snapshot


def changed_ranges(old,new):
    """Identify changed files and the smallest enclosing line interval, including deletions."""
    for name in sorted(old.keys() | new.keys()):
        if name not in new:
            yield name+" (删除)"
        elif name not in old:
            yield name+" (新增)"
        elif old[name][0]!=new[name][0]:
            a,b=old[name][1],new[name][1]
            if a is None or b is None:
                yield name
                continue
            start=end=0
            size=min(len(a),len(b))
            while start<size and a[start]==b[start]:
                start+=1
            while end<size-start and a[-1-end]==b[-1-end]:
                end+=1
            last=len(b)-end
            if last==start:
                yield f"{name}:{max(1,start)} 附近删除"
            else:
                yield f"{name}:{start+1}" + (f"-{last}" if last>start+1 else "")
