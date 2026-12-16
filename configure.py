#!/usr/bin/python3
"""Configure the local checkout. No network, logins, project grants or downloads."""
import argparse
import hashlib
import tempfile
import json
import os
import plistlib
import shutil
import sys
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLIST = 'local.agentcast.quotameter.login.plist'


def configuration(root):
    return dict(members={
        "codex": dict(kind="codex", label="Codex（OpenAI 的 GPT）", short="GPT", login=["login"],
                      cmd=[str(root/'bin/codex'), "-c", "mcp_servers={}", "-c", "features.multi_agent=false",
                           "-c", 'web_search="disabled"', "--disable", "apps", "--disable", "hooks",
                           "--disable", "shell_tool", "--disable", "unified_exec"]),
        "antigravity": dict(kind="agy", label="Antigravity（Google 的 Gemini）", short="Gemini",
                            model="gemini-4-neon-high", cmd=[str(root/'bin/agy'), "--sandbox", "--mode",
                                                           "plan", "--disable-slash-commands"])
    }, tested={}, scenes={})


def private_directory(folder):
    if folder.resolve()!=folder:
        raise ValueError(f"目录不能包含链接 {folder}")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if folder.stat().st_uid!=os.getuid():
        raise ValueError("目录归属异常")


def create_once(dest,data):
    if dest.is_symlink():
        raise ValueError(f"目标不能为链接 {dest.name}")
    if dest.exists():
        if not dest.is_file() or dest.read_bytes()!=data:
            raise ValueError(f"已存在其他配置，保留原文件 {dest.name}")
        return
    with dest.open("xb") as out:
        out.write(data)


COPY_OPT_IN=b"allow-copy-with-cage-always-v1\n"


def copy_opted_in(root):
    flag=root/'var'/'copy-approval'
    try:
        info=flag.lstat()
    except FileNotFoundError:
        return False
    if (flag.resolve()!=flag or not stat.S_ISREG(info.st_mode) or info.st_nlink!=1
            or info.st_uid!=os.getuid() or info.st_mode & 0o077 or info.st_size!=len(COPY_OPT_IN)):
        raise ValueError("invalid local copy permission")
    with os.fdopen(os.open(flag,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as stream:
        if not os.path.samestat(info,os.fstat(stream.fileno())) or stream.read()!=COPY_OPT_IN:
            raise ValueError("invalid local copy permission")
    return True


def set_copy_approval(root,mode):
    private_directory(root/'var')
    flag=root/'var'/'copy-approval'
    current=copy_opted_in(root)
    if mode=='always' and not current:
        with os.fdopen(os.open(flag,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as out:
            out.write(COPY_OPT_IN)
    elif mode=='ask' and current:
        flag.unlink()


def setup_clients(root, paths):
    for folder in ('bin','var','runs'):
        private_directory(root/folder)
    resolved={}
    for tool,arg in paths.items():
        dest=root/'bin'/tool
        path=arg or (dest if dest.exists() else shutil.which(tool)) or Path.home()/'.local/bin'/tool
        path=Path(path).expanduser().absolute()
        if not path.is_file() or not os.access(path,os.X_OK):
            raise ValueError(f"请先安装 {tool}，或用 --{tool} 指定可信的可执行文件")
        if (dest.is_symlink() or dest.exists()) and dest.resolve()!=path.resolve():
            raise ValueError(f"不会覆盖已有的 bin/{tool}")
        resolved[dest]=path
    cfg=root/'var/config.json'
    if cfg.is_symlink():raise ValueError("配置不能为链接")
    actual=configuration(root)
    if cfg.exists():
        current=json.loads(cfg.read_text())
        if current.get('members')!=actual['members'] or current.get('scenes')!={}:
            raise ValueError("已有自定义配置，已保留，请先在本机核对 var/config.json")
    for dest,path in resolved.items():
        if not dest.exists():dest.symlink_to(path)
    if not cfg.exists():
        create_once(cfg,(json.dumps(actual,ensure_ascii=False,indent=2)+'\n').encode())


def install_plugin(root,home,*,upgrade=False):
    profile=home/'.claude-cage'
    if not profile.is_dir():raise ValueError("请先初始化 Cage")
    dest=profile/'plugins/agent-cast'
    private_directory(dest)
    src=root/'native/agent-cast'
    server=(src/'server.py').read_text()
    marker='ROOT = Path(__file__).resolve().parents[2]'
    if server.count(marker)!=1:raise ValueError("插件源码入口已变更")
    binding='ROOT = Path('+repr(str(root))+')'
    files={'server.py':server.replace(marker,binding).encode()}
    for name in ['i18n.json','plugin.json']:
        files[name]=(src/name).read_bytes()
    if not upgrade:
        for name,data in files.items():
            create_once(dest/name,data)
        return
    # Compare the vendor file after removing only the expected local path binding.
    known={'server.py':'818165803c4a4e432f28209ad20d0687e682f93a1229716cda4b316fd8119a09',
           'plugin.json':'b00e918efefd070db056a906b951a76eb2e875971ea52a4cc800d97de2d1ce1a',
           'i18n.json':'43b6974e909e2d20047e20eb077f82d86d88bfdfb555217b88d8c961fa7a9fcd'}
    v12={'server.py':'e78ac1afcf7fc9aab8005cdb6f7621674974f72b249ae643d7f129043f8d443d',
         'plugin.json':'1690e2b3b69e916f410ffd5742ee66a2f1ebd957ed9414d7ed93413dc7c7994f',
         'i18n.json':'68137ceba5db9ab947c86450dfc15fdbeb6f675a8b15f06cefba3bffa7b88033'}
    v13={'server.py':'2d4db5cf713f10a806b37aa36d411821c7ca799091cc090944bb3ed4509184bd',
         'plugin.json':'58815582f982e19b08a485c692e87c102d9146c9c100ccca7154a2cbae53629f',
         'i18n.json':'ee81b84c9ab4e0fbfaf38304f484466552d1abb0add62d3c13c4522be0d14a90'}
    v14={'server.py':'4b9b0d81f5f60f9473b038db68c6f3d1c158049d2ab858ba9d2f4b10078d82e3',
         'plugin.json':'6ad5e33afdf780d38a4fc38d1bcde508d92f86f272348f4301c592e382f6f8aa',
         'i18n.json':'9fa41a2d2fa2c819825a7701cc71660eefe5e226163346612a69f32fddf59b84'}
    v15={'server.py':'ed05dc7a710e8de521203a23204b9b0c8220cd8c27f16d967359ad0e207f5f72',
         'plugin.json':'0efc08bcb831676f05474698afff10143999a8390d950580e3adaa2320f08ef6',
         'i18n.json':'8b05ee73722137c53c8c338f8fef25c34216ebd07e6bbb040bf71c97bbd5d723'}
    v16={'server.py':'0f029c55476c55c88b3bee33d1e7aa763386b9c5cb49854350fea75992c73f0f',
         'plugin.json':'35ef1059bc1ecd45d059e214be77c728147ddfb562e97e42c63df2dd25a8c7a7',
         'i18n.json':'bee9ce1c8f1affe354ce3ffd9c440952295cd6ffb67f045bb8b30143456e1ec6'}
    v161={'server.py':'a71d04fb224e300275b129a78cf32e97073cfc30fdcd022751fd7a8a8f62e631',
          'plugin.json':'8043e8d6aa7d71cbdabffac84ae31a8b0b2e128dcb69a397e74b8ee69f3e8613',
          'i18n.json':'ac52ba120b57e2fe2e4c68e1bc5e190640af88cfe9cd8efdcc06d0eb2126bef7'}
    v17={'server.py':'2ef03fa8cf4fd07d1bbf054807041aa8e6d0b9ca594a1feee92ee455264b6ce9',
         'plugin.json':'4668b2a33d6eab4fca552810a70db97a786d32ce3689641335676e635efc6c28',
         'i18n.json':v161['i18n.json']}
    old={}
    for name,data in files.items():
        f=dest/name
        if f.is_symlink() or not f.is_file() or f.stat().st_nlink!=1 or f.stat().st_uid!=os.getuid():
            raise ValueError('插件文件异常，未覆盖')
        raw=f.read_bytes()
        if raw==data:continue
        normalized=raw
        if name=='server.py':
            bindings=[binding]
            if home in root.parents:
                bindings.append('ROOT = Path.home() / '+json.dumps(str(root.relative_to(home)),ensure_ascii=False))
            matched=next((b for b in bindings if b.encode() in raw),None)
            if not matched:raise ValueError('插件绑定其他目录，未覆盖')
            normalized=raw.replace(matched.encode(),marker.encode(),1)
        if hashlib.sha256(normalized).hexdigest() not in (known[name],v12[name],v13[name],v14[name],v15[name],v16[name],v161[name],v17[name]):
            raise ValueError('插件有自定义修改，未覆盖')
        old[name]=raw
    def replace(name,data):
        with tempfile.NamedTemporaryFile(dir=dest,delete=False) as out:
            out.write(data)
        os.replace(out.name,dest/name)
    changed=[]
    try:
        for name,previous in old.items():
            if (dest/name).read_bytes()!=previous:raise ValueError('插件刚刚变化，停止升级')
            replace(name,files[name])
            changed.append(name)
    except Exception:
        for name in changed:replace(name,old[name])
        raise


def login_item(root,home):
    app=root/'Cast Meter.app'
    if not (app/'Contents/MacOS/CastMeter').is_file():
        raise ValueError("请先构建 Cast Meter.app")
    folder=home/'Library/LaunchAgents'
    private_directory(folder)
    data=plistlib.loads((root/'meter'/PLIST).read_bytes())
    dest=folder/PLIST
    # Migrate only our exact legacy login item for this checkout.
    old=dict(data,ProgramArguments=data['ProgramArguments'][:-1]+[str(root/'三家额度.app')])
    data['ProgramArguments'][-1]=str(app)
    if dest.is_symlink():raise ValueError("拒绝修改登录项链接")
    if dest.is_file():
        before=dest.read_bytes()
        try:existing=plistlib.loads(before)
        except (plistlib.InvalidFileException,ValueError):raise ValueError("无法识别已有登录项，未修改")
        if existing==data:return
        if existing!=old:raise ValueError("已有自定义登录项，未修改")
        with tempfile.NamedTemporaryFile(dir=folder,delete=False) as out:
            out.write(plistlib.dumps(data))
        try:
            if dest.is_symlink() or dest.read_bytes()!=before:raise ValueError("登录项已改变，停止迁移")
            os.replace(out.name,dest)
        finally:Path(out.name).unlink(missing_ok=True)
    else:create_once(dest,plistlib.dumps(data))


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--codex',type=Path)
    parser.add_argument('--agy',type=Path)
    install=parser.add_mutually_exclusive_group()
    install.add_argument('--install-plugin',action='store_true')
    install.add_argument('--upgrade-plugin',action='store_true')
    parser.add_argument('--upgrade-project',metavar='NAME')
    parser.add_argument('--login-item',action='store_true')
    parser.add_argument('--onedrive',action='store_true',help='Use OneDrive/Documents/Research on this Mac')
    parser.add_argument('--copy-approval',choices=['ask','always'],
                        help='Only with Cage Always allow. Enable or revoke unattended project copies on this Mac.')
    args=parser.parse_args()
    if args.copy_approval:
        if len(sys.argv)!=3:
            parser.error("Use --copy-approval ask or --copy-approval always on its own.")
        set_copy_approval(ROOT,args.copy_approval)
        print('Cage 始终允许时，副本派活免确认。' if args.copy_approval=='always' else '副本派活已恢复单次确认。')
        return
    if args.onedrive:
        sys.path.insert(0,str(ROOT/'handoff'))
        import onedrive
        private_directory(ROOT/'var')
        try:base=onedrive.configure(ROOT/'var'/'onedrive-root')
        except onedrive.Stop as exc:raise ValueError(str(exc)) from None
        print('已设置 OneDrive/Documents/Research。本机旧目录保留，未上传旧项目或授权 Cage。')
    if not (args.install_plugin or args.upgrade_plugin or args.upgrade_project or args.login_item or args.onedrive) or args.codex or args.agy:
        setup_clients(ROOT,{'codex':args.codex,'agy':args.agy})
        print('已准备派活和额度配置，未调用模型。')
    if args.install_plugin or args.upgrade_plugin:
        if not (ROOT/'var/config.json').is_file():raise ValueError('请先配置客户端')
        install_plugin(ROOT,Path.home(),upgrade=args.upgrade_plugin)
        print('已写入本地插件。请在 Cage 中重载并核对权限。默认逐次确认，已有授权不会被修改。')
    if args.upgrade_project:
        sys.path.insert(0,str(ROOT/'handoff'))
        import project
        try:project.upgrade_rules(args.upgrade_project)
        except project.Stop as exc:raise ValueError(str(exc)) from None
        print('项目规则已更新。请在新对话中使用。')
    if args.login_item:
        login_item(ROOT,Path.home())
        print('已设置下次登录 macOS 时打开额度面板。')


if __name__=='__main__':
    try:main()
    except (ValueError,OSError) as e:sys.exit(str(e))
