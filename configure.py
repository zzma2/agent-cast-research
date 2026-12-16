#!/usr/bin/python3
"""Configure the local checkout. No network, logins, project grants or downloads."""
import argparse
import json
import os
import plistlib
import shutil
import sys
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


def install_plugin(root,home):
    profile=home/'.claude-cage'
    if not profile.is_dir():raise ValueError("请先初始化 Cage")
    dest=profile/'plugins/agent-cast'
    private_directory(dest)
    src=root/'native/agent-cast'
    server=(src/'server.py').read_text()
    marker='ROOT = Path(__file__).resolve().parents[2]'
    if server.count(marker)!=1:raise ValueError("插件源码入口已变更")
    server=server.replace(marker,'ROOT = Path('+repr(str(root))+')')
    create_once(dest/'server.py',server.encode())
    for name in ['i18n.json','plugin.json']:
        create_once(dest/name,(src/name).read_bytes())


def login_item(root,home):
    app=root/'三家额度.app'
    if not (app/'Contents/MacOS/CastMeter').is_file():
        raise ValueError("请先构建三家额度.app")
    folder=home/'Library/LaunchAgents'
    private_directory(folder)
    data=plistlib.loads((root/'meter'/PLIST).read_bytes())
    data['ProgramArguments'][-1]=str(app)
    create_once(folder/PLIST,plistlib.dumps(data))


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--codex',type=Path)
    parser.add_argument('--agy',type=Path)
    parser.add_argument('--install-plugin',action='store_true')
    parser.add_argument('--login-item',action='store_true')
    args=parser.parse_args()
    if not (args.install_plugin or args.login_item) or args.codex or args.agy:
        setup_clients(ROOT,{'codex':args.codex,'agy':args.agy})
        print('已准备派活和额度配置，未调用模型。')
    if args.install_plugin:
        if not (ROOT/'var/config.json').is_file():raise ValueError('请先配置客户端')
        install_plugin(ROOT,Path.home())
        print('已写入本地插件。请在 Cage 中核对权限，保留逐次确认。')
    if args.login_item:
        login_item(ROOT,Path.home())
        print('已设置下次登录 macOS 时打开额度面板。')


if __name__=='__main__':
    try:main()
    except (ValueError,OSError) as e:sys.exit(str(e))
