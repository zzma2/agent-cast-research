import Foundation

// No task content, identifiers or CLI output are accepted as display strings.
struct Activity: Decodable {
    enum Phase: String, Decodable {
        case planning, waiting, reviewing, ready, returned, complete, failed
        var active: Bool { self == .planning || self == .waiting || self == .reviewing }
        var title: String {
            switch self {
            case .planning: return tr("正在分工")
            case .waiting: return tr("等待助手返回")
            case .reviewing: return tr("正在复核")
            case .ready: return tr("待领取")
            case .returned: return tr("已回传 Claude")
            case .complete: return tr("汇总完成")
            case .failed: return tr("本轮未完成")
            }
        }
    }
    enum Step: String, Decodable {
        case consult, copy, generate, reading, editing, command, testing, reply, checking, done, failed
        var title: String {
            switch self {
            case .consult: return tr("正在咨询")
            case .copy: return tr("处理项目副本")
            case .generate: return tr("生成源码")
            case .reading: return tr("查阅文件")
            case .editing: return tr("修改文件")
            case .command: return tr("执行命令")
            case .testing: return tr("运行测试")
            case .reply: return tr("生成回复")
            case .checking: return tr("核对返回内容")
            case .done: return tr("已返回")
            case .failed: return tr("未成功")
            }
        }
    }
    struct Member: Decodable {
        let state: Step
        let started, at: Double
    }
    let phase: Phase
    let started, updated: Double
    let expires: Double?
    let members: [String:Member]

    static func duration(_ seconds: Double) -> String {
        let n=Int(max(0,min(86400,seconds)))
        return String(format:"%02d:%02d",n/60,n%60)
    }
    func elapsed(_ now: Double) -> String {
        Activity.duration((phase.active ? now : updated)-started)
    }

    static func read(_ base: URL, now: Double) -> [Activity] {
        let folder=base.appendingPathComponent("var/activity",isDirectory:true)
        let directory=open(folder.path,O_RDONLY|O_DIRECTORY|O_NOFOLLOW_ANY)
        guard directory >= 0 else { return [] }
        defer {close(directory)}
        guard let names=try? FileManager.default.contentsOfDirectory(atPath:folder.path) else {return []}
        var rows=[Activity]()
        for name in names where name.range(of:"^[a-f0-9]{24}\\.json$",options:.regularExpression) != nil {
            let fd=openat(directory,name,O_RDONLY|O_NOFOLLOW|O_NONBLOCK)
            guard fd >= 0 else { continue }
            defer {close(fd)}
            var st=stat()
            guard fstat(fd,&st)==0, st.st_uid==getuid(), st.st_nlink==1,
                  (st.st_mode & S_IFMT)==S_IFREG, st.st_size>0, st.st_size<=2048,
                  let data=try? FileHandle(fileDescriptor:fd,closeOnDealloc:false).read(upToCount:2048),
                  let row=try? JSONDecoder().decode(Activity.self,from:data),
                  row.updated<=now+1, row.started<=row.updated, now-row.started<=3600,
                  row.members.keys.allSatisfy({["codex","gemini"].contains($0)}),
                  row.members.values.allSatisfy({$0.started>=row.started && $0.at >= $0.started && $0.at <= row.updated})
                  else {continue}
            if row.phase == .ready, let expires=row.expires, now>=expires {continue}
            let age=now-row.updated
            if age < (row.phase.active ? 25 : row.phase == .ready ? 900 : 90) { rows.append(row) }
        }
        func rank(_ row:Activity)->Int { row.phase.active ? 2 : row.phase == .ready ? 1 : 0 }
        return rows.sorted { (rank($0),$0.started) > (rank($1),$1.started) }
    }
}
