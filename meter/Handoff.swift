import AppKit

private let members=MeterMember.all.map { $0.id }
private let appNames=MeterMember.all.map { $0.app }
private let launchWords=tr("先看 WRITER.md 和 PROGRESS.md，核对每项进度，按优先级和依赖继续未完成事项。只读相关文件，完成后更新进度。")
private let finishWords=tr("请按事项将完成、验证、下一步和相关相对路径合并到 PROGRESS.md，总计 500 字内。保留未完成和未验证项，然后停止写入。")
private let unavailable=tr("无法读取交接状态。请检查文稿目录权限后刷新。")
private func titleFor(_ id:String)->String {
    guard let i=members.firstIndex(of:id) else{return tr("未知")}
    return appNames[i]
}
func bridge(_ request:Obj)->Obj {
    let proc=Process(),output=Pipe(),input=Pipe()
    proc.executableURL=URL(fileURLWithPath:"/usr/bin/python3")
    proc.arguments=["-I","-B",root.appendingPathComponent("handoff/panel.py").path]
    proc.currentDirectoryURL=root
    proc.standardOutput=output;proc.standardInput=input;proc.standardError=FileHandle.nullDevice
    do {
        let data=try JSONSerialization.data(withJSONObject:request)
        try proc.run()
        try input.fileHandleForWriting.write(contentsOf:data)
        try input.fileHandleForWriting.close()
        let raw=output.fileHandleForReading.readDataToEndOfFile()
        proc.waitUntilExit()
        if let item=try JSONSerialization.jsonObject(with:raw) as? Obj {return localizedRow(item)}
    }catch{}
    return ["problem":unavailable]
}
final class TopView:NSView {
    override var isFlipped:Bool{true}
    override func draw(_ rect:NSRect){
        NSColor.windowBackgroundColor.setFill()
        rect.fill()
    }
}
final class AccentButton:NSButton {
    var primary=false
    override func draw(_ dirtyRect:NSRect){
        let selected=primary || state == .on
        let bg:NSColor = selected && isEnabled ? (isHighlighted ? .selectedContentBackgroundColor : .controlAccentColor) : .quaternaryLabelColor
        bg.setFill()
        let box=bounds.insetBy(dx:4,dy:3)
        NSBezierPath(roundedRect:box,xRadius:9,yRadius:9).fill()
        let fg:NSColor = !isEnabled ? .secondaryLabelColor : selected ? .white:.labelColor
        let a:[NSAttributedString.Key:Any]=[.font:NSFont.systemFont(ofSize:14,weight:selected ? .semibold:.medium),.foregroundColor:fg]
        let text=((selected && !primary ? "✓  ":"")+title) as NSString
        let size=text.size(withAttributes:a)
        text.draw(at:NSPoint(x:(bounds.width-size.width)/2,y:(bounds.height-size.height)/2),withAttributes:a)
    }
}
final class MemoField:NSTextField {
    override func performKeyEquivalent(with event:NSEvent)->Bool{
        if event.modifierFlags.intersection(.deviceIndependentFlagsMask) == .command {
            let actions=["v":"paste:","c":"copy:","x":"cut:","a":"selectAll:","z":"undo:"]
            if let s=actions[event.charactersIgnoringModifiers ?? ""] {
                return NSApp.sendAction(Selector(s),to:nil,from:self)
            }
        }
        return super.performKeyEquivalent(with:event)
    }
}

final class Handoff:NSObject,NSWindowDelegate,NSTextFieldDelegate {
    let content=TopView(frame:NSRect(x:0,y:0,width:556,height:641))
    lazy var window:NSWindow={
        let w=NSWindow(contentRect:content.bounds,styleMask:[.titled,.closable,.miniaturizable],backing:.buffered,defer:false)
        w.title=tr("项目接手");w.contentView=content;w.isReleasedWhenClosed=false;w.delegate=self
        w.center()
        return w
    }()
    let picker=NSPopUpButton(), owner=NSTextField(labelWithString:""), status=NSTextField(labelWithString:"")
    let age=NSTextField(labelWithString:""),counter=NSTextField(labelWithString:"")
    let progress=NSTextView(),field=MemoField(wrappingLabelWithString:"")
    let next=NSTextField(labelWithString:""),message=NSTextField(wrappingLabelWithString:"")
    let detail=NSTextField(labelWithString:"")
    let save=NSButton(),launch=AccentButton(),bind=NSButton(),refresh=NSButton(),folder=NSButton(),create=NSButton()
    let closeCopy=NSButton(),startCopy=NSButton(),front=NSButton()
    let mode=NSSegmentedControl(labels:[tr("桌面端"),tr("终端")],trackingMode:.selectOne,target:nil,action:nil)
    var modal=false
    var cloud:Bool {row["cloud"] as? Bool == true}
    var setup:Bool {row["setup"] as? Bool == true}
    var session:String {row["session"] as? String ?? ""}
    var held:Bool{!session.isEmpty}
    var desktop:Bool{mode.selectedSegment==0}
    func desktopHint()->String{
        switch selected {
        case "claude":return tr("在 Cage 内点 Claude Desktop → Code → 使用此项目，选择「%@」。",current)
        case "gemini":return tr("在 Antigravity 的本地项目里选择「%@」文件夹，勿选共享项目的上级目录。",current)
        default:return tr("在 ChatGPT 的 Codex 中核对「%@」，选择本地项目后粘贴接手语。",current)
        }
    }
    let choices=[AccentButton(),AccentButton(),AccentButton()]
    var row=Obj(),loading=false
    var lastPoll:Timer?
    var current:String{row["name"] as? String ?? ""}
    var selected=""
    var dirty:Bool{field.stringValue != (row["memo"] as? String ?? "")}
    var busy:Bool{row["busy"] as? Bool == true}
    var valid:Bool{row["rev"] != nil && row["problem"] == nil}
    var unknown:Bool{row["unknown"] as? Bool == true}
    var healthy:Bool{row["healthy"] as? Bool == true}
    var ownerID:String{row["owner"] as? String ?? ""}
    var phase:String{row["phase"] as? String ?? ""}
    func add(_ v:NSView,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat){
        v.frame=NSRect(x:x,y:y,width:w,height:h);content.addSubview(v)
    }
    func label(_ v:NSTextField,_ s:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ size:CGFloat=13,_ weight:NSFont.Weight = .regular,_ color:NSColor = .labelColor,_ h:CGFloat=21){
        v.stringValue=s;v.font = .systemFont(ofSize:size,weight:weight);v.textColor=color;add(v,x,y,w,h)
    }
    func button(_ b:NSButton,_ text:String,_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ a:Selector,_ plain:Bool=false){
        b.title=text;b.target=self;b.action=a;b.bezelStyle = .rounded
        b.isBordered = !plain
        b.font = .systemFont(ofSize:chinese ? 13:12,weight:plain ? .medium:.regular)
        if plain{b.contentTintColor = .controlAccentColor}
        add(b,x,y,w,31)
    }
    func line(_ y:CGFloat){
        let l=NSBox();l.boxType = .separator;add(l,22,y,512,1)
    }
    override init(){
        super.init()
        picker.target=self;picker.action=#selector(change)
        picker.font = .systemFont(ofSize:15,weight:.medium);picker.controlSize = .large
        add(picker,19,14,208,36)
        button(create,tr("新建项目"),231,16,105,#selector(newProject))
        button(folder,tr("打开目录"),343,16,103,#selector(showFolder))
        button(refresh,tr("刷新"),453,16,84,#selector(reload))
        label(owner,"",24,60,389,13,.medium)
        label(status,"",413,61,117,12,.medium);status.alignment = .right
        line(92)
        label(NSTextField(labelWithString:""),tr("交接进度"),24,109,125,15,.semibold)
        label(age,"",158,111,371,12,.regular,.secondaryLabelColor);age.alignment = .right
        let scroll=NSScrollView()
        scroll.hasVerticalScroller=true;scroll.autohidesScrollers=true
        scroll.borderType = .noBorder;scroll.drawsBackground=true;scroll.backgroundColor = .textBackgroundColor
        scroll.wantsLayer=true;scroll.layer?.cornerRadius=9
        add(scroll,23,139,510,134)
        progress.frame=NSRect(x:0,y:0,width:scroll.contentSize.width,height:scroll.contentSize.height)
        progress.isEditable=false;progress.isSelectable=true;progress.drawsBackground=false;progress.isRichText=false
        progress.autoresizingMask = [.width];progress.isHorizontallyResizable=false;progress.isVerticallyResizable=true
        progress.textContainer?.widthTracksTextView=true;progress.textContainerInset=NSSize(width:9,height:10)
        scroll.documentView=progress
        label(next,tr("下一步补记（优先）"),24,292,247,14,.semibold)
        label(counter,"",296,294,142,11,.regular,.secondaryLabelColor);counter.alignment = .right
        button(save,tr("仅保存"),441,285,98,#selector(saveOnly))
        field.isEditable=true;field.isSelectable=true;field.usesSingleLineMode=false;field.drawsBackground=true
        field.isBezeled=true;field.bezelStyle = .roundedBezel;field.font = .systemFont(ofSize:13)
        field.placeholderString=tr("可选。写一句接下来要做的事，切换时一起保存。")
        field.delegate=self;field.cell?.wraps=true;field.cell?.isScrollable=false;field.maximumNumberOfLines=0;field.lineBreakMode = .byCharWrapping
        add(field,23,320,510,68)
        label(NSTextField(labelWithString:""),tr("接手应用"),24,405,110,14,.semibold)
        label(detail,"",133,407,396,12,.regular,.secondaryLabelColor);detail.alignment = .right
        for (i,b) in choices.enumerated(){
            b.tag=i;b.setButtonType(.pushOnPushOff);b.bezelStyle = .rounded;b.controlSize = .large
            b.target=self;b.action=#selector(choose(_:));b.title=appNames[i]
            b.font = .systemFont(ofSize:14,weight:.medium)
            add(b,18+CGFloat(i*174),433,172,39)
        }
        label(NSTextField(labelWithString:""),tr("打开方式"),24,489,82,13,.medium)
        mode.target=self;mode.action=#selector(changeMode)
        mode.selectedSegment=0
        add(mode,111,482,425,33)
        folder.toolTip=tr("在 Finder 中打开当前项目。要共享的文件可直接放在这个目录里。")
        label(message,"",24,518,508,12,.regular,.secondaryLabelColor,49)
        line(573)
        button(closeCopy,tr("复制收尾语"),13,592,100,#selector(copyWords(_:)),true)
        button(startCopy,tr("复制接手语"),111,592,100,#selector(copyWords(_:)),true)
        closeCopy.toolTip=finishWords;startCopy.toolTip=launchWords
        button(bind,tr("登记到 Cage"),210,592,117,#selector(rebind))
        button(front,tr("回到桌面端"),210,592,117,#selector(bringBack))
        button(launch,tr("打开客户端"),332,587,206,#selector(openClient))
        launch.primary=true;launch.controlSize = .large;launch.frame.size.height=40;launch.bezelColor = .controlAccentColor
        bind.isHidden=true
        controls()
    }
    func show(){
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps:true)
        if !dirty && !loading{load(current,keep:true)}
    }
    func windowDidBecomeKey(_ notification:Notification){
        if !modal && !loading && !dirty && valid && NSApp.modalWindow==nil && (!busy || lastPoll?.isValid != true){load(current,keep:true)}
    }
    func windowWillClose(_ notification:Notification){lastPoll?.invalidate()}
    func windowShouldClose(_ sender:NSWindow)->Bool {
        if dirty && !confirm(tr("放弃未保存的下一步？"),tr("还没有写入项目。"),tr("放弃")){return false}
        field.stringValue=row["memo"] as? String ?? ""
        return true
    }
    func tell(_ text:String,_ color:NSColor = .secondaryLabelColor){
        message.stringValue=text;message.textColor=color
    }
    func hint(){
        if let e=row["problem"] as? String {tell(e,.systemRed);return}
        if setup {tell(tr("请先确认原电脑已停止写入，项目已完整下载。接入不会自动授权 Cage。"));return}
        guard valid else {tell(tr("先新建一个项目。只会共享这个新建的目录。"));return}
        if held {
            if let w=row["warning"] as? String,!w.isEmpty{tell(w,.systemOrange);return}
            tell(desktopHint()+(cloud ? tr("\n换电脑前结束接手，等 OneDrive 同步完成。"):tr("\n保存并停止原任务后再结束接手。此操作不会关闭应用。")))
            return
        }
        if busy {
            let m=row["native"] as? Bool == true ? tr("请先保存并退出这个项目的 Cage 终端，再刷新。") :
                (phase=="waiting" || phase=="starting" ? tr("正在打开终端，请稍候。不会自动发送任务。") :
                tr("切换前，请在原会话粘贴收尾语并退出。若额度用完，直接退出后补写下一步。"))
            tell(m,.secondaryLabelColor);return
        }
        if selected=="claude" && !healthy{tell(cloud && row["canBind"] as? Bool == true ? tr("使用 Claude Code 前，核对目录后点「登记到 Cage」。也可直接选 Codex 或 Antigravity。"):tr("请先在 Cage 解锁并检查项目绑定及网络。也可选择 Codex 或 Antigravity。"),.systemOrange);return}
        if unknown{tell(tr("无法核实 Cage 是否占用。确认旧会话已停止写入后再继续。"),.systemOrange);return}
        if phase=="failed"{tell(row["error"] as? String ?? tr("请核对客户端状态。"),.systemOrange);return}
        if phase=="expired"{tell(tr("终端未在 45 秒内打开，请重试。"),.systemOrange);return}
        if phase=="aborted" || phase=="interrupted"{tell(tr("上次客户端未正常退出，请先核对已保存的进度。"),.systemOrange);return}
        if dirty && field.stringValue.isEmpty {tell(tr("保存后将清空临时补记，保留进度正文。"),.systemOrange);return}
        if phase=="unchanged" && !dirty{tell(tr("上次会话未更新进度。额度中断时可在「下一步」补写一句。"));return}
        if desktop{
            tell(desktopHint()+(cloud ? tr("\n换机前请确认原电脑已结束接手，两端 OneDrive 已同步。"):tr("\n请先停止其他窗口的写入。")))
            return
        }
        tell(selected=="gemini" ? tr("首次使用请自行审阅数据授权。打开后粘贴接手语，确认后再发送。") :
             tr("打开前请停止其他窗口的写入。可复制接手语，到新会话粘贴发送。"))
    }
    func controls(){
        let free=valid && !busy && !loading
        picker.isEnabled = !loading && picker.numberOfItems>0
        refresh.isEnabled = !loading
        create.isEnabled = !loading
        folder.isEnabled = !loading && !current.isEmpty
        if field.isEditable != free {field.isEditable=free;field.isSelectable=free}
        counter.stringValue=tr("%@ / 180 字",String(field.stringValue.unicodeScalars.count))
        let ok=field.stringValue.unicodeScalars.count<=180
        counter.textColor=ok ? .secondaryLabelColor:.systemRed
        save.isEnabled=free && dirty && ok
        for (i,b) in choices.enumerated(){
            b.isEnabled=free
            b.state=members[i]==selected ? .on:.off;b.needsDisplay=true
        }
        let use=titleFor(selected)
        detail.stringValue=selected=="" ? "" : selected==ownerID ? tr("继续使用 ")+use:titleFor(ownerID)+"   →   "+use
        mode.isEnabled=free
        front.isHidden = !held;front.isEnabled = held && !loading && (ownerID != "claude" || healthy)
        bind.isHidden = held || row["canBind"] as? Bool != true;bind.isEnabled=free
        launch.title=busy ? tr("等待原会话退出") : (dirty ? tr("保存并"):"")+(selected==ownerID ? tr("打开 "):tr("交给 "))+use
        if !valid{launch.title=setup ? tr("接入项目"):tr("打开客户端")}
        if held{launch.title=tr("结束桌面接手")}
        launch.needsDisplay=true
        launch.isEnabled=((held || setup) && !loading) || (free && ok && members.contains(selected) && (selected != "claude" || healthy))
        startCopy.isEnabled=valid;closeCopy.isEnabled=valid
    }
    func controlTextDidChange(_ obj:Notification){controls();hint()}
    @objc func changeMode(){controls();hint()}
    @objc func choose(_ b:NSButton){
        selected=members[b.tag];controls();hint()
    }

    @objc func copyWords(_ sender:NSButton){
        let pb=NSPasteboard.general
        pb.clearContents()
        pb.setString(sender === closeCopy ? finishWords:launchWords,forType:.string)
        tell(sender===closeCopy ? tr("已复制。粘贴给原会话，请它整理进度后退出。"):tr("已复制。粘贴到新会话并发送即可继续，未复制项目内容。"),.systemGreen)
    }
    func confirm(_ title:String,_ body:String,_ yes:String)->Bool{
        modal=true;defer{modal=false}
        let alert=NSAlert();alert.messageText=title;alert.informativeText=body
        alert.addButton(withTitle:yes);alert.addButton(withTitle:tr("取消"))
        return alert.runModal() == .alertFirstButtonReturn
    }
    func discardOK()->Bool{ !dirty || confirm(tr("放弃未保存的下一步？"),tr("若要保留，请先点「仅保存」。"),tr("放弃")) }
    func update(_ payload:Obj,_ completion:@escaping(Obj)->Void){
        if loading{return}
        loading=true;controls()
        DispatchQueue.global(qos:.userInitiated).async {
            let result=bridge(payload)
            DispatchQueue.main.async{
                self.loading=false;self.controls();completion(result)
            }
        }
    }
    func load(_ name:String="",remember:Bool=false,notice:String="",keep:Bool=false){
        if !keep{tell(tr("正在读取项目状态…"))}
        update(["action":"view","name":name,"remember":remember]){[self] result in
            display(result,keep:keep)
            if !notice.isEmpty && result["problem"]==nil {tell(notice)}
        }
    }
    func display(_ result:Obj,keep:Bool=false){
        lastPoll?.invalidate()
        let previous=current
        row=result
        let items=row["projects"] as? [String] ?? []
        picker.removeAllItems();picker.addItems(withTitles:items);picker.selectItem(withTitle:current)
        if !keep || previous != current || !members.contains(selected) {selected=ownerID}
        if held{mode.selectedSegment=0;selected=ownerID}
        let fn=titleFor(ownerID)
        let other=row["native"] as? Bool==true
        let phaseText=["waiting":tr("等待终端"),"starting":tr("启动检查中"),"running":tr("客户端已打开"),"unchanged":tr("进度未变"),"updated":tr("进度已更新"),"saved":tr("已保存"),"aborted":tr("异常退出"),"failed":tr("启动失败"),"interrupted":tr("会话已断开"),"expired":tr("请求已过期")]
        var desc=busy ? tr("接手中"):unknown ? tr("占用待核实"):tr("可接手")
        if held{desc=tr("桌面接手中")}
        else if other{desc=tr("Cage 终端占用")}
        else if let s=phaseText[phase]{desc=s+(!busy && !unknown ? tr("  ·  可接手"):"")}
        let who=busy ? (row["who"] as? String ?? ownerID) : ownerID
        owner.stringValue=(cloud ? "OneDrive  ·  ":"")+(valid ? (other ? tr("主写标记 ")+fn:(busy ? titleFor(who):tr("主写 ")+fn))+"   ·   "+desc : (setup ? tr("待接入"):tr("等待选择项目")))
        status.stringValue = healthy ? tr("●   Cage 检查通过") : valid ? (row["bound"] as? Bool == true ? tr("Cage 未就绪"):tr("Cage 未绑定")):""
        status.textColor=healthy ? .systemGreen:.systemOrange
        let ts=row["modified"] as? Double ?? 0
        age.stringValue=valid ? tr("文件更新于  ")+timeString(ts,"M/d HH:mm:ss"):""
        let initial=row["initial"] as? Bool == true
        var s=row["body"] as? String ?? ""
        if initial{s=tr("尚未记录任务\n\n在下方写下一步，或直接打开客户端开始工作。\n接手时只读取已保存的进度和相关文件。")}
        if setup{s="OneDrive / Documents / Research / "+current+tr("\n\n点「打开目录」核对项目，再点「接入项目」。不会覆盖已有文件。")}
        if s.hasPrefix("# 进度\n"){s=String(s.dropFirst("# 进度\n".count))}
        field.stringValue=row["memo"] as? String ?? ""
        next.stringValue=initial ? tr("接下来做什么") : tr("下一步补记（优先）")
        if initial && !field.stringValue.isEmpty{s=tr("已记录下一步，等待第一次执行。\n\n任务完成后，请在当前应用中更新 PROGRESS.md。")}
        let para=NSMutableParagraphStyle();para.lineSpacing=3
        progress.textStorage?.setAttributedString(NSAttributedString(string:s,attributes:[.font:NSFont.systemFont(ofSize:13),.foregroundColor:NSColor.labelColor,.paragraphStyle:para]))
        progress.scrollRangeToVisible(NSRange(location:0,length:0))
        controls();hint()
        if !held && busy && window.isVisible && !window.isMiniaturized{
            lastPoll=Timer.scheduledTimer(withTimeInterval:3,repeats:false){[weak self] _ in
                guard let h=self,h.window.isVisible,!h.loading,!h.dirty else{return}
                h.load(h.current,keep:true)
            }
        }
    }
    @objc func change(){
        if !discardOK(){picker.selectItem(withTitle:current);return}
        load(picker.titleOfSelectedItem ?? "",remember:true)
    }
    @objc func reload(){if discardOK(){load(current,keep:true)}}
    @objc func showFolder(){
        update(["action":"folder","name":current]){[self] result in
            guard let path=result["path"] as? String else{tell(tr("无法定位项目目录。"),.systemRed);return}
            NSWorkspace.shared.open(URL(fileURLWithPath:path))
        }
    }
    private weak var createButton:NSButton?
    @objc private func changeLead(_ sender:NSSegmentedControl){
        createButton?.title=sender.selectedSegment==0 ? tr("新建并登记到 Cage"):tr("只新建项目")
    }
    private func projectPrompt(new:Bool,detail:String)->(String,String)?{
        modal=true;defer{modal=false}
        let a=NSAlert()
        a.messageText=new ? tr("新建共享项目"):tr("接入「%@」？",current)
        a.informativeText=detail
        let button=a.addButton(withTitle:new ? tr("新建并登记到 Cage"):tr("接入"))
        a.addButton(withTitle:tr("取消"))
        let area=NSView(frame:NSRect(x:0,y:0,width:406,height:new ? 78:34))
        let n=NSTextField(frame:NSRect(x:0,y:48,width:406,height:26))
        if new {
            n.placeholderString=tr("项目名称");area.addSubview(n);createButton=button
        }
        defer{createButton=nil}
        let label=NSTextField(labelWithString:tr("主持应用"))
        label.frame=NSRect(x:0,y:7,width:68,height:20);area.addSubview(label)
        let lead=NSSegmentedControl(labels:appNames,trackingMode:.selectOne,target:self,action:#selector(changeLead(_:)))
        lead.segmentDistribution = .fillProportionally
        lead.frame=NSRect(x:69,y:1,width:337,height:32);lead.selectedSegment=0
        lead.setAccessibilityLabel(tr("首个主持应用"));area.addSubview(lead)
        a.accessoryView=area
        if new{a.window.initialFirstResponder=n}
        guard a.runModal() == .alertFirstButtonReturn, members.indices.contains(lead.selectedSegment) else{return nil}
        return (new ? n.stringValue:current,members[lead.selectedSegment])
    }
    @objc func newProject(){
        guard discardOK() else{return}
        let detail=(cloud ? tr("新项目保存在 OneDrive / Documents / Research。"):tr("新项目保存在「共享项目」。"))+tr("选 Claude Code 会将新目录登记到 Cage。选 Codex 或 Antigravity 可直接开始，无需登记。")
        if let (name,lead)=projectPrompt(new:true,detail:detail){createOrBind("create",name,lead:lead)}
    }
    @objc func rebind(){
        let detail=cloud ? tr("将允许本机 Cage 读写此 OneDrive 项目中的全部文件。请先点「打开目录」核对内容。不会共享上级目录。"):tr("只会尝试绑定该项目的空白目录。")
        if confirm(tr("登记「%@」？",current),detail,tr("登记")){createOrBind("bind",current)}
    }
    func createOrBind(_ action:String,_ name:String,lead:String="claude"){
        let localOnly=action=="create" && lead != "claude"
        tell(localOnly ? tr("正在新建项目…"):tr("正在登记…"))
        var req:Obj=["action":action,"name":name]
        if action=="create"{req["owner"]=lead}
        if action=="bind" && cloud{req["rev"]=row["rev"]}
        update(req){[self] out in
            if let problem=out["problem"] as? String {
                if dirty{tell(problem,.systemOrange)}else{load("",notice:problem)}
            }else{load(name,notice:localOnly ? tr("已创建，由 %@ 主持。需要 Claude Code 时再登记到 Cage。",titleFor(lead)):tr("已登记。点「打开目录」放入文件，或直接选择客户端。"))}
        }
    }
    @objc func saveOnly(){submit("save")}
    @objc func openClient(){
        if setup {
            let detail=(row["custom"] as? Bool == true ? tr("请先核对已有 AGENTS.md，它将原样保留并由助手读取。"):"")+tr("为这个目录初始化交接记录，随 OneDrive 同步。不会向 Cage 授权。")
            let name=current
            var req:Obj=["action":"connect","name":name,"identity":row["identity"] ?? []]
            if row["chooseOwner"] as? Bool==true {
                guard let (_,lead)=projectPrompt(new:false,detail:detail) else{return}
                req["owner"]=lead
            }else if !confirm(tr("接入「%@」？",name),detail+tr("保留已同步的主持应用。"),tr("接入")){return}
            update(req){[self] out in
                if let problem=out["problem"] as? String {tell(problem,.systemOrange);return}
                load(name,notice:tr("已接入。需要使用 Claude Code 时，请核对目录并点「登记到 Cage」。"))
            }
            return
        }
        if !held{submit(desktop ? "desktop":"launch");return}
        guard confirm(tr("结束「%@」的桌面接手？",current),tr("请先保存文件并停止 %@ 中的任务。仅解除接手占用，不会关闭应用或停止任务。",titleFor(ownerID)),tr("已停止写入，结束接手")) else{return}
        update(["action":"release","name":current,"session":session,"stopped":true]){[self] out in
            if let s=out["problem"] as? String{tell(s,.systemOrange);return}
            load(current,notice:cloud ? tr("已结束接手。换机前请等两端 OneDrive 同步完成。"):"")
        }
    }
    @objc func bringBack(){
        update(["action":"front","session":session,"name":current]){[self] out in
            if let s=out["problem"] as? String{tell(s,.systemOrange)}else{hint()}
        }
    }

    func submit(_ action:String){
        if unknown && !confirm(tr("无法核实 Cage 占用情况"),tr("请确认旧会话已退出，其他窗口已停止写入。"),tr("已停止，继续")){return}
        let name=current
        let req:Obj=["action":action,"name":name,"who":selected,"memo":field.stringValue,"rev":row["rev"] as? String ?? "","unknown":unknown]
        tell(action=="save" ? tr("正在保存…"):tr("正在检查写入状态…"))
        update(req){[self] result in
            if let e=result["problem"] as? String{tell(e,.systemOrange);return}
            if action=="desktop"{load(name);return}
            if action=="save"{load(name,notice:tr("已保存到 PROGRESS.md，没有调用模型。"),keep:true);return}
            guard let key=result["key"] as? String,key.count==32,key.allSatisfy({$0.isHexDigit}) else{tell(unavailable,.systemOrange);return}
            let state=cloud ? "handoff-onedrive":"handoff"
            let script=root.appendingPathComponent("var/"+state+"/.panel/"+key+".command")
            if NSWorkspace.shared.open(script) {
                load(name,keep:true)
            } else {
                update(["action":"cancel","name":name,"key":key]){_ in self.load(name)}
            }
        }
    }
}
