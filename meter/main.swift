import AppKit

let root = Bundle.main.bundleURL.deletingLastPathComponent()
let panelWidth: CGFloat = 438
let panelHeight: CGFloat = 526
typealias Obj = [String:Any]
let names = ["Claude","Codex","Gemini"]
let colors = [NSColor(red:0.85,green:0.40,blue:0.25,alpha:1),NSColor(red:0.07,green:0.57,blue:0.45,alpha:1),NSColor(red:0.25,green:0.46,blue:0.86,alpha:1)]
func timeString(_ epoch:Double,_ fmt:String)->String {
    let f=DateFormatter()
    f.locale=Locale.current
    f.dateFormat=fmt
    return f.string(from:Date(timeIntervalSince1970:epoch))
}
func integer(_ n:Int)->String {NumberFormatter.localizedString(from:n as NSNumber,number:.decimal)}
func pc(_ n:Double)->String {String(format:n.rounded()==n ? "%.0f%%":"%.1f%%",n)}
func collect(_ flag:String) -> Data {
    let proc=Process(), pipe=Pipe()
    proc.executableURL=URL(fileURLWithPath:"/usr/bin/python3")
    proc.arguments=["-I","-B",root.appendingPathComponent("meter/quota.py").path,"--json",flag]
    proc.currentDirectoryURL=root
    proc.standardOutput=pipe
    proc.standardError=FileHandle.nullDevice
    proc.standardInput=FileHandle.nullDevice
    do {try proc.run()} catch {return Data()}
    let result=pipe.fileHandleForReading.readDataToEndOfFile()
    proc.waitUntilExit()
    return result
}
final class Board:NSView {
    override var isFlipped:Bool { true }
    var data=Obj(), busy=false, failed=false
    var footerButtons=[NSButton]()
    let nextRun=NSButton()
    var runs=[Activity]()
    var selectedRun:Double?
    var liveHeight:CGFloat { runs.isEmpty ? 0 : 94 }
    private var timer:Timer?
    private var reading=false
    private var visibleRun:Activity? {runs.first(where:{$0.started==selectedRun}) ?? runs.first}
    func showActivity(_ values:[Activity]){
        let previous=liveHeight
        runs=values
        if !runs.contains(where:{$0.started==selectedRun}) {selectedRun=nil}
        if let run=visibleRun,let index=runs.firstIndex(where:{$0.started==run.started}){
            nextRun.title="\(index+1)/\(runs.count)  ›"
        }
        nextRun.isHidden=runs.count<2
        if previous != liveHeight {
            let size=NSSize(width:panelWidth,height:panelHeight+liveHeight)
            setFrameSize(size)
            (NSApp.delegate as? Delegate)?.popup.contentSize=size
            for button in footerButtons.dropFirst(){button.frame.origin.y=487+liveHeight}
        }
        needsDisplay=true
    }
    @objc private func advance(){
        guard let run=visibleRun,let i=runs.firstIndex(where:{$0.started==run.started}) else{return}
        selectedRun=runs[(i+1)%runs.count].started
        showActivity(runs)
    }
    private func sample(){
        guard !reading else{return}
        reading=true
        DispatchQueue.global(qos:.utility).async {
            let values=Activity.read(root,now:Date().timeIntervalSince1970)
            DispatchQueue.main.async {
                self.reading=false
                if self.timer != nil { self.showActivity(values) }
            }
        }
    }
    func watch(){
        stopWatching()
        let t=Timer(timeInterval:1,repeats:true){[weak self] _ in self?.sample()}
        timer=t
        RunLoop.main.add(t,forMode:.common)
        sample()
    }
    func stopWatching(){
        timer?.invalidate()
        timer=nil
        selectedRun=nil
    }
    override init(frame rect:NSRect) {
        super.init(frame:rect)
        nextRun.frame=NSRect(x:210,y:292,width:70,height:25)
        nextRun.isBordered=false;nextRun.isHidden=true
        nextRun.font = .systemFont(ofSize:12,weight:.medium)
        nextRun.contentTintColor = .controlAccentColor
        nextRun.target=self;nextRun.action = #selector(advance)
        nextRun.toolTip=tr("下一轮记录")
        addSubview(nextRun)
        for (label,x,w,action) in [(tr("刷新"),330.0,92.0,#selector(refresh)),(tr("任务记录"),11.0,94.0,#selector(logs)),(tr("项目接手"),104.0,115.0,#selector(handoff)),(tr("使用说明"),220.0,96.0,#selector(helpPage)),(tr("退出"),350.0,72.0,#selector(quit))]{
            let b=NSButton(title:label,target:self,action:action)
            b.frame=NSRect(x:x,y:action == #selector(refresh) ? 13:487,width:w,height:29)
            b.bezelStyle = .rounded
            b.font = .systemFont(ofSize:12)
            b.isBordered=action == #selector(refresh)
            b.contentTintColor = action == #selector(handoff) ? .controlAccentColor : .secondaryLabelColor
            footerButtons.append(b)
            addSubview(b)
        }
    }
    required init?(coder:NSCoder){fatalError()}
    @objc func quit(){NSApp.terminate(nil)}
    @objc func refresh(){update(true)}
    @objc func logs(){NSWorkspace.shared.open(root.appendingPathComponent("runs"))}
    @objc func handoff(){
        (NSApp.delegate as? Delegate)?.openHandoff()
    }
    @objc func helpPage(){NSWorkspace.shared.open(root.appendingPathComponent(chinese ? "README.md":"README.en.md"))}
    func feed(_ raw:Data){
        if let d=try? JSONSerialization.jsonObject(with:raw) as? Obj, d["accounts"] != nil {
            data=d;failed=false
        } else {failed=true}
        needsDisplay=true
    }
    func update(_ force:Bool=false){
        if busy{return}
        busy=true;needsDisplay=true;footerButtons.first?.isEnabled=false
        let warmStart=data.isEmpty
        DispatchQueue.global(qos:.userInitiated).async{
            if warmStart {
                let cached=collect("--cached")
                DispatchQueue.main.async{self.feed(cached)}
            }
            let raw=collect(force ? "--refresh":"--normal")
            DispatchQueue.main.async{
                self.busy=false;self.footerButtons.first?.isEnabled=true;self.feed(raw)
            }
        }
    }
    func label(_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat=12,_ weight:NSFont.Weight = .regular,_ color:NSColor = .labelColor,_ right:Bool=false,_ number:Bool=false){
        let a:[NSAttributedString.Key:Any]=[.font:number ? NSFont.monospacedDigitSystemFont(ofSize:size,weight:weight) : NSFont.systemFont(ofSize:size,weight:weight),.foregroundColor:color]
        let text=s as NSString
        text.draw(at:NSPoint(x:right ? x-text.size(withAttributes:a).width:x,y:y),withAttributes:a)
    }
    func box(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ r:CGFloat,_ c:NSColor){
        c.setFill();NSBezierPath(roundedRect:NSRect(x:x,y:y,width:w,height:h),xRadius:r,yRadius:r).fill()
    }
    func drawActivity(_ run:Activity,_ now:Double){
        let muted=NSColor.secondaryLabelColor
        label(run.phase.active ? tr("协作进度") : tr("最近活动"),20,296,14,.semibold)
        label(timeString(run.started,"HH:mm:ss"),126,299,11,.regular,muted,false,true)
        label(tr("本轮用时")+"  "+run.elapsed(now),416,299,11,.medium,muted,true,true)
        box(12,321,414,61,9,NSColor.labelColor.withAlphaComponent(0.045))
        for (i,name) in names.enumerated(){
            let x=CGFloat(12+138*i)
            if i>0 {box(x,332,1,38,0,.separatorColor)}
            let member=run.members[name.lowercased()]
            let absent=i>0 && member==nil
            let failed=i==0 ? run.phase == .failed : member?.state == .failed
            let caption=i==0 ? run.phase.title : member?.state.title ?? (run.phase == .planning ? tr("等待派发") : tr("未参与"))
            box(x+12,338,7,7,3.5,absent ? .tertiaryLabelColor:colors[i])
            label(name,x+26,332,13,.semibold,absent ? muted:.labelColor)
            label(caption,x+12,355,12,.regular,failed ? .systemRed:absent ? muted:.labelColor)
        }
    }
    override func draw(_ rect:NSRect){
        let muted=NSColor.secondaryLabelColor
        let accounts=data["accounts"] as? Obj ?? [:]
        let rows=data["recent"] as? [Obj] ?? []
        let now=Date().timeIntervalSince1970
        let last=names.compactMap{(accounts[$0] as? Obj)?["at"] as? Double}.max() ?? 0
        box(0,0,panelWidth,bounds.height,0,.windowBackgroundColor)
        label(tr("订阅额度"),20,14,19,.semibold)
        let caption=failed ? tr("读取失败，显示上次快照") : busy ? tr("正在更新…") : last>0 ? tr("更新于 %@ · 本地时间",timeString(last,"HH:mm:ss")):tr("等待首次刷新")
        label(caption,115,21,11,.regular,failed ? .systemOrange:muted)
        label(tr("账号"),21,55,11,.medium,muted)
        label(tr("5 小时剩余"),141,55,11,.medium,muted)
        label(tr("7 天剩余"),287,55,11,.medium,muted)
        for (i,name) in names.enumerated(){
            let acct=accounts[name] as? Obj ?? [:]
            let y=CGFloat(76+71*i)
            let color=colors[i]
            let ts=(acct["at"] as? Double) ?? 0
            let old=failed || acct["error"] != nil || (ts>0 && now-ts>=180)
            box(12,y,414,66,9,.controlBackgroundColor)
            box(23,y+18,7,7,3.5,color)
            label(name,36,y+10,15,.semibold)
            let sub=old ? (ts>0 && now-ts<3600 ? tr("旧值 ")+timeString(ts,"HH:mm") : tr("暂无有效数据")) : [tr("Cage 默认账号"),"ChatGPT","Antigravity"][i]
            label(sub,36,y+36,11,.regular,old ? .systemOrange:muted)
            for (j,k) in ["short","week"].enumerated(){
                let x=CGFloat(141+146*j)
                guard now-ts<3600, let obj=acct[k] as? Obj, let used=obj["used"] as? Double, ((obj["reset"] as? Double) ?? now+1)>now else {
                    label("—",x,y+7,17,.medium,muted)
                    label(failed || acct["error"] != nil ? tr("刷新失败"):(accounts.isEmpty || busy ? tr("读取中"):tr("未提供")),x,y+39,11,.regular,muted)
                    continue
                }
                let n=100-used
                label(pc(n),x,y+5,17,.semibold,.labelColor,false,true)
                label(tr("已用 ")+pc(used),x+121,y+11,10,.regular,muted,true,true)
                box(x,y+31,121,4,2,.quaternaryLabelColor)
                box(x,y+31,121*n/100,4,2,n<10 ? .systemRed:color)
                let reset=(obj["reset"] as? Double).map{tr("%@ 重置",timeString($0,"M/d HH:mm"))} ?? tr("重置时间未知")
                label(reset,x,y+40,11,.regular,muted)
            }
        }
        if let run=visibleRun {drawActivity(run,now)}
        NSGraphicsContext.saveGraphicsState()
        defer {NSGraphicsContext.restoreGraphicsState()}
        let shift=NSAffineTransform()
        shift.translateX(by:0,yBy:liveHeight)
        shift.concat()
        label("Agent Cast",20,304,15,.semibold)
        label(tr("近 7 天的子模型用量 · 含缓存"),416,306,11,.regular,muted,true)
        let cols:[CGFloat]=[273,407]
        label(tr("任务时间"),24,335,11,.medium,muted)
        label("Codex tokens",cols[0],335,11,.medium,muted,true)
        label(tr("Gemini 估算 tokens"),cols[1],335,11,.medium,muted,true)
        for (i,r) in rows.prefix(4).enumerated() {
            let y=CGFloat(358+i*23)
            if let date=r["date"] as? String, let t=r["time"] as? String {
                label(date.suffix(5).replacingOccurrences(of:"-",with:"/")+"   "+t,24,y,12,.regular,muted,false,true)
            }
            for (j,k) in names.dropFirst().enumerated(){
                let n=(r[k] as? [Int])?.first
                label(n.map(integer) ?? (r.keys.contains(k) ? tr("未知"):"—"),cols[j],y,12,.medium,.labelColor,true,true)
            }
        }
        if rows.isEmpty {label(tr("最近 7 天没有可用记录"),24,375,12,.regular,muted)}
        box(21,452,396,1,0,.separatorColor)
        label(tr("共 %@ 轮",String(rows.count)),24,460,12,.medium)
        for (j,k) in names.dropFirst().enumerated() {
            let numbers=rows.compactMap{($0[k] as? [Int])?.first}
            let partial=numbers.count<rows.filter{$0.keys.contains(k)}.count
            let val=numbers.isEmpty ? "—":(partial ? "≥ ":"")+integer(numbers.reduce(0,+))
            label(val,cols[j],459,13,.semibold,colors[j+1],true,true)
        }
    }
}
final class Delegate:NSObject, NSApplicationDelegate, NSPopoverDelegate {
    func popoverDidClose(_ notification:Notification){ board.stopWatching() }
    let item=NSStatusBar.system.statusItem(withLength:NSStatusItem.variableLength)
    let popup=NSPopover()
    let desk=Handoff()
    @objc func openHandoff(){
        popup.performClose(nil)
        desk.show()
    }
    @objc func onHandoffRequest(_ event:Notification){openHandoff()}
    let board=Board(frame:NSRect(x:0,y:0,width:panelWidth,height:panelHeight))
    func applicationDidFinishLaunching(_ notification:Notification){
        if CommandLine.arguments.contains("--render-handoff"){
            NSApp.appearance=NSAppearance(named:.aqua)
            let sample=CommandLine.arguments.contains("--sample")
            var row:Obj=["projects":[tr("协作项目")],"name":tr("协作项目"),"owner":"claude","healthy":true,"rev":"sample","initial":true,"modified":Date().timeIntervalSince1970]
            if sample {
                row["initial"]=false
                row["body"]=tr("目标：统计非空分数并保留零值\n完成：实现 summarize，增加缺失值测试\n验证：已有 8 项通过，空列表未测\n下一步：验证空列表并复核均值\n相关文件：scores.py、test_scores.py")
            }
            desk.display(row)
            desk.choose(desk.choices[1])
            if CommandLine.arguments.contains("--held"){
                row["session"]="test";row["owner"]="codex";row["who"]="codex"
                row["busy"]=true;row["phase"]="desktop";desk.display(row)
            }
            let w=desk.window
            w.displayIfNeeded();desk.content.layoutSubtreeIfNeeded()
            if let bitmap=desk.content.bitmapImageRepForCachingDisplay(in:desk.content.bounds){
                desk.content.cacheDisplay(in:desk.content.bounds,to:bitmap)
                try? bitmap.representation(using:.png,properties:[:])?.write(to:root.appendingPathComponent(CommandLine.arguments.contains("--held") ? "var/desktop-held.png" : (sample ? "var/desktop-example.png":"var/desktop-empty.png")))
            }
            NSApp.terminate(nil);return
        }
        if CommandLine.arguments.contains("--render"){
            NSApp.appearance=NSAppearance(named:.aqua)
            board.feed(collect("--cached"))
            board.showActivity(Activity.read(root,now:Date().timeIntervalSince1970))
            let w=NSWindow(contentRect:board.bounds,styleMask:.borderless,backing:.buffered,defer:false)
            w.contentView=board;w.displayIfNeeded();board.layoutSubtreeIfNeeded()
            if let bitmap=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:Int(board.bounds.width)*2,
                pixelsHigh:Int(board.bounds.height)*2,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,
                isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0){
                bitmap.size=board.bounds.size
                board.cacheDisplay(in:board.bounds,to:bitmap)
                try? bitmap.representation(using:.png,properties:[:])?.write(to:root.appendingPathComponent("var/preview.png"))
            }
            NSApp.terminate(nil);return
        }
        let controller=NSViewController()
        controller.view=board
        popup.contentViewController=controller;popup.behavior = .transient;popup.delegate=self
        if let b=item.button {
            b.title=tr(" 额度")
            b.image=NSImage(systemSymbolName:"chart.bar.fill",accessibilityDescription:"Cast Meter")
            b.imagePosition = .imageLeading
            b.target=self;b.action = #selector(toggle)
            b.sendAction(on:[.leftMouseUp,.rightMouseUp])
            b.toolTip=tr("查看额度  ·  右键直接打开项目接手")
        }
        DistributedNotificationCenter.default().addObserver(self,selector:#selector(onHandoffRequest(_:)),name:Notification.Name("local.agentcast.showHandoff"),object:nil)
        if CommandLine.arguments.contains("--handoff"){openHandoff()}
        else if CommandLine.arguments.contains("--show") {toggle()}
    }
    func applicationShouldHandleReopen(_ sender:NSApplication,hasVisibleWindows flag:Bool)->Bool{
        if !popup.isShown {toggle()}
        return true
    }
    @objc func toggle(){
        if NSApp.currentEvent?.type == .rightMouseUp || (NSApp.currentEvent?.modifierFlags.contains(.control) == true) {openHandoff();return}
        guard let b=item.button else{return}
        if popup.isShown {popup.performClose(nil);return}
        popup.show(relativeTo:b.bounds,of:b,preferredEdge:.minY)
        board.watch()
        board.update()
    }
}
if CommandLine.arguments.contains("--handoff"),NSRunningApplication.runningApplications(withBundleIdentifier:"local.agentcast.quotameter").contains(where:{$0.processIdentifier != ProcessInfo.processInfo.processIdentifier}) {
    DistributedNotificationCenter.default().postNotificationName(Notification.Name("local.agentcast.showHandoff"),object:nil,userInfo:nil,deliverImmediately:true)
    exit(0)
}
let app=NSApplication.shared
let delegate=Delegate()
app.delegate=delegate
app.setActivationPolicy(.accessory)
app.run()
