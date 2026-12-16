"""Host-only progress snapshots. Never persist task text or send events back to a model."""
import json
import os
import re
import secrets
import stat
import tempfile
import threading
import time

CURRENT=threading.local()
PHASES={"planning","waiting","reviewing","ready","returned","complete","failed"}
STATES={"consult","copy","generate","reading","editing","command","testing","reply",
        "checking","done","failed"}


class Run:
    def __init__(self,root):
        self.folder=root/"var"/"activity"
        self.path=self.folder/(secrets.token_hex(12)+".json")
        self.lock=threading.Lock()
        self.stop=threading.Event()
        self.members={}
        self.started=None
        self.expires=None
        self.phase=None

    def start(self,phase):
        try:
            for folder in (self.folder.parent,self.folder):
                if folder.resolve()!=folder:
                    return
                folder.mkdir(mode=0o700,exist_ok=True)
                info=folder.lstat()
                if not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode & 0o022:
                    return
            now=time.time()
            for path in self.folder.iterdir():
                if re.fullmatch(r"[0-9a-f]{24}\.json",path.name):
                    try:
                        if now-path.lstat().st_mtime>1800:
                            path.unlink()
                    except OSError:
                        pass
            self.started=now
            self.set_phase(phase)
            threading.Thread(target=self._heartbeat,daemon=True).start()
        except (OSError,RuntimeError):
            self.started=None

    def _heartbeat(self):
        while not self.stop.wait(5):
            with self.lock:
                if not self.stop.is_set():
                    self._write()

    def _write(self):
        if self.started is None:
            return
        tmp=None
        try:
            if self.folder.resolve()!=self.folder:
                return
            with tempfile.NamedTemporaryFile("w",dir=self.folder,delete=False) as f:
                tmp=f.name
                json.dump(dict(started=self.started,updated=time.time(),phase=self.phase,
                               expires=self.expires,members=self.members),f)
            os.replace(tmp,self.path)
        except (OSError,RuntimeError):
            if tmp:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass

    def set_phase(self,phase):
        if phase not in PHASES:
            return
        with self.lock:
            self.phase=phase
            if phase in ("returned","ready","complete","failed"):
                self.stop.set()
            self._write()

    def mark(self,who,state):
        if who not in ("codex","gemini") or state not in STATES:
            return
        with self.lock:
            member=self.members.setdefault(who,{"started":time.time()})
            if member.get("state")==state:
                return
            member.update(state=state,at=time.time())
            self._write()

    def call(self,who,state,fn,*args):
        self.mark(who,state)
        CURRENT.observer=lambda event:self.mark(who,event)
        try:
            result=fn(*args)
        except Exception:
            self.mark(who,"failed")
            raise
        else:
            self.mark(who,"done")
            return result
        finally:
            CURRENT.observer=None


def observe(state):
    observer=getattr(CURRENT,"observer",None)
    if observer:
        observer(state)


def event(row):
    """Only classify known client events. Never store tool arguments, responses or identifiers."""
    if not isinstance(row,dict):
        return
    if row.get("event")=="step_update":
        step=row.get("step_update")
        if not isinstance(step,dict):
            return
        if step.get("step_type")=="agent_response":
            return observe("reply")
        tool=step.get("tool_name")
        info=step.get("tool_info")
        params=info.get("parameters") if isinstance(info,dict) else None
        command=params.get("CommandLine",params.get("command","")) if isinstance(params,dict) else ""
    elif row.get("type") in ("item.started","item.completed"):
        item=row.get("item")
        if not isinstance(item,dict):
            return
        tool=item.get("type")
        command=item.get("command","")
    else:
        return
    if tool in ("command_execution","run_command"):
        cmd=command[:1024].lower() if isinstance(command,str) else ""
        if re.search(r"\b(pytest|unittest|jest|vitest|ctest|test|tests)\b|\btest_\w+\.py\b",cmd):
            observe("testing")
        elif re.search(r"\b(cat|head|tail|sed|rg|grep|ls|find|wc|less|pwd)\b",cmd):
            observe("reading")
        else:
            observe("command")
    elif tool in ("file_change","apply_patch","replace_file_content","multi_replace_file_content",
                  "write_to_file","edit_file","write_file"):
        observe("editing")
    elif tool in ("view_file","read_file","list_dir","grep_search","find_by_name","view_file_outline"):
        observe("reading")
    elif tool=="agent_message":
        observe("reply")
