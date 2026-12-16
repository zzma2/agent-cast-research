import AppKit

private let members=["claude","codex","gemini"]
private let launchWords="先看 WRITER.md 和 PROGRESS.md，核对每项进度，按优先级和依赖继续未完成事项。只读相关文件，完成后更新进度。"
private let finishWords="请按事项将完成、验证、下一步和相关相对路径合并到 PROGRESS.md，总计 500 字内。保留未完成和未验证项，然后停止写入。"
private let unavailable="无法读取交接状态。请检查文稿目录权限后刷新。"
private func titleFor(_ id:String)->String {
    guard let i=members.firstIndex(of:id) else{return "未知"}
    return names[i]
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
        if let item=try JSONSerialization.jsonObject(with:raw) as? Obj {return item}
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
// A menu-bar app has no standard Edit menu to dispatch these shortcuts.
final class TaskTextView:NSTextView {
    override func performKeyEquivalent(with event:NSEvent)->Bool{
        if event.modifierFlags.intersection(.deviceIndependentFlagsMask) == .command {
            switch event.charactersIgnoringModifiers {
            case "v":pasteAsPlainText(nil);return true
            case "c":copy(nil);return true
            case "x":cut(nil);return true
            case "a":selectAll(nil);return true
            case "z":undoManager?.undo();return true
            default:break
            }
        }
        return super.performKeyEquivalent(with:event)
    }
}

final class TaskDialog {
    let alert=NSAlert()
    let policy=NSPopUpButton(frame:NSRect(x:81,y:0,width:329,height:31),pullsDown:false)
    let input=TaskTextView()
    let who:String
    init(who:String,modes:[String],chatModes:[String]){
        self.who=who
        let claude=who=="claude"
        alert.messageText="任务分工 · "+titleFor(who)
        alert.informativeText=claude
            ? "可混合多项任务，也可单独点名。例：比较两篇论文，只请 Codex 复核计算，再帮我写封邮件。派活仍需逐次确认。"
            : "可一次描述多项任务。当前助手独立完成，只有 Claude 主写时可以派活。"
        let v=TopView(frame:NSRect(x:0,y:0,width:410,height:226))
        let label=NSTextField(labelWithString:"协作方式")
        label.frame=NSRect(x:0,y:5,width:80,height:22);v.addSubview(label)
        policy.addItems(withTitles:claude ? modes : ["只用当前助手"])
        if claude {
            policy.menu?.addItem(.separator())
            policy.addItems(withTitles:chatModes.map{$0+" · 本对话"})
        }
        policy.isEnabled=claude
        v.addSubview(policy)
        let caption=NSTextField(labelWithString:"本次任务（可选，可分行，也可粘贴指令后再写）")
        caption.frame=NSRect(x:0,y:43,width:410,height:21);v.addSubview(caption)
        let scroll=NSScrollView(frame:NSRect(x:0,y:68,width:410,height:126))
        scroll.hasVerticalScroller=true;scroll.autohidesScrollers=true;scroll.borderType = .bezelBorder
        input.frame=NSRect(origin:.zero,size:scroll.contentSize)
        input.isRichText=false;input.importsGraphics=false;input.allowsUndo=true
        input.font = .systemFont(ofSize:14)
        input.isAutomaticQuoteSubstitutionEnabled=false;input.isAutomaticDashSubstitutionEnabled=false
        input.isAutomaticTextReplacementEnabled=false;input.isAutomaticSpellingCorrectionEnabled=false
        input.autoresizingMask = [.width];input.isHorizontallyResizable=false;input.isVerticallyResizable=true
        input.textContainer?.widthTracksTextView=true;input.textContainerInset=NSSize(width:6,height:7)
        input.setAccessibilityLabel("本次任务")
        scroll.documentView=input;v.addSubview(scroll)
        let note=NSTextField(labelWithString:"仅复制到剪贴板。请在目标对话中粘贴并发送，不会切换写入者。")
        note.textColor = .secondaryLabelColor;note.font = .systemFont(ofSize:12)
        note.frame=NSRect(x:0,y:201,width:410,height:21);v.addSubview(note)
        alert.accessoryView=v
        alert.addButton(withTitle:"复制指令")
        alert.addButton(withTitle:"取消")
        alert.window.initialFirstResponder=input
    }
    // Only the selected policy reaches Python. Free text stays in the editor until copy.
    var request:Obj {
        let choice=policy.titleOfSelectedItem ?? ""
        return ["action":"compose","mode":choice.components(separatedBy:" · ")[0],
                "scope":choice.hasSuffix(" · 本对话") ? "chat":"once","who":who]
    }
    func message(_ policyText:String)->String {
        let text=input.string
        return text.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty
            ? policyText : policyText+"\n\n本次任务\n"+text
    }
}
final class Handoff:NSObject,NSWindowDelegate,NSTextFieldDelegate {
    let content=TopView(frame:NSRect(x:0,y:0,width:556,height:641))
    lazy var window:NSWindow={
        let w=NSWindow(contentRect:content.bounds,styleMask:[.titled,.closable,.miniaturizable],backing:.buffered,defer:false)
        w.title="项目接手";w.contentView=content;w.isReleasedWhenClosed=false;w.delegate=self
        w.center()
        return w
    }()
    let picker=NSPopUpButton(), owner=NSTextField(labelWithString:""), status=NSTextField(labelWithString:"")
    let age=NSTextField(labelWithString:""),counter=NSTextField(labelWithString:"")
    let progress=NSTextView(),field=MemoField(wrappingLabelWithString:"")
    let next=NSTextField(labelWithString:""),message=NSTextField(wrappingLabelWithString:"")
    let detail=NSTextField(labelWithString:"")
    let save=NSButton(),launch=AccentButton(),bind=NSButton(),refresh=NSButton(),folder=NSButton(),create=NSButton()
    let closeCopy=NSButton(),startCopy=NSButton(),files=NSButton(),front=NSButton()
    let tasks=NSButton(),papers=NSButton()
    let mode=NSSegmentedControl(labels:["桌面端","终端"],trackingMode:.selectOne,target:nil,action:nil)
    var modal=false
    var session:String {row["session"] as? String ?? ""}
    var held:Bool{!session.isEmpty}
    var desktop:Bool{mode.selectedSegment==0}
    func desktopHint()->String{
        switch selected {
        case "claude":return "在 Cage 内点 Claude Desktop → Code → 使用此项目，选择「"+current+"」。"
        case "gemini":return "在 Antigravity 的本地项目里选择「"+current+"」文件夹，勿选共享项目的上级目录。"
        default:return "在 ChatGPT 的 Codex 中核对「"+current+"」，选择本地项目后粘贴接手语。"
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
        b.font = .systemFont(ofSize:13,weight:plain ? .medium:.regular)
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
        add(picker,19,14,244,36)
        button(create,"新建项目",265,16,94,#selector(newProject))
        button(folder,"打开目录",361,16,94,#selector(showFolder))
        button(refresh,"刷新",457,16,82,#selector(reload))
        label(owner,"",24,60,315,14,.medium)
        label(status,"",329,61,201,12,.medium);status.alignment = .right
        line(92)
        label(NSTextField(labelWithString:""),"交接进度",24,109,125,15,.semibold)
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
        label(next,"下一步补记（优先）",24,292,247,14,.semibold)
        label(counter,"",296,294,142,11,.regular,.secondaryLabelColor);counter.alignment = .right
        button(save,"仅保存",447,285,89,#selector(saveOnly))
        field.isEditable=true;field.isSelectable=true;field.usesSingleLineMode=false;field.drawsBackground=true
        field.isBezeled=true;field.bezelStyle = .roundedBezel;field.font = .systemFont(ofSize:13)
        field.placeholderString="可选。写一句接下来要做的事，切换时一起保存。"
        field.delegate=self;field.cell?.wraps=true;field.cell?.isScrollable=false;field.maximumNumberOfLines=0;field.lineBreakMode = .byCharWrapping
        add(field,23,320,510,68)
        label(NSTextField(labelWithString:""),"由谁继续",24,405,110,14,.semibold)
        label(detail,"",133,407,396,12,.regular,.secondaryLabelColor);detail.alignment = .right
        for (i,b) in choices.enumerated(){
            b.tag=i;b.setButtonType(.pushOnPushOff);b.bezelStyle = .rounded;b.controlSize = .large
            b.target=self;b.action=#selector(choose(_:));b.title=["Claude · Cage","Codex","Gemini"][i]
            b.font = .systemFont(ofSize:14,weight:.medium)
            add(b,18+CGFloat(i*174),433,172,39)
        }
        label(NSTextField(labelWithString:""),"打开",24,489,38,13,.medium)
        mode.target=self;mode.action=#selector(changeMode)
        mode.selectedSegment=0
        add(mode,63,482,151,33)
        button(tasks,"任务分工…",221,481,105,#selector(taskDialog))
        button(papers,"检索文献…",325,481,105,#selector(paperDialog))
        tasks.toolTip="一次描述多项任务，可逐项点名或沿用对话设置。只复制，不发送。"
        papers.toolTip="手动输入公开关键词，在 Mac 本地检索题录。"
        files.toolTip="把选定文件的副本放进本项目的「资料」目录，可在 Cage 中读取。"
        button(files,"添加文件…",429,481,109,#selector(addFiles))
        folder.toolTip="用 Finder 查看项目文件。选中文件按空格可预览。"
        label(message,"",24,518,508,12,.regular,.secondaryLabelColor,49)
        line(573)
        button(closeCopy,"复制收尾语",13,592,100,#selector(copyWords(_:)),true)
        button(startCopy,"复制接手语",111,592,100,#selector(copyWords(_:)),true)
        closeCopy.toolTip=finishWords;startCopy.toolTip=launchWords
        button(bind,"登记到 Cage",210,592,117,#selector(rebind))
        button(front,"回到桌面端",210,592,117,#selector(bringBack))
        button(launch,"打开客户端",332,587,206,#selector(openClient))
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
        if dirty && !confirm("放弃未保存的下一步？","还没有写入项目。","放弃"){return false}
        field.stringValue=row["memo"] as? String ?? ""
        return true
    }
    func tell(_ text:String,_ color:NSColor = .secondaryLabelColor){
        message.stringValue=text;message.textColor=color
    }
    func hint(){
        if let e=row["problem"] as? String {tell(e,.systemRed);return}
        guard valid else {tell("先新建一个项目。只会共享这个新建的目录。");return}
        if held {
            if let w=row["warning"] as? String,!w.isEmpty{tell(w,.systemOrange);return}
            tell(desktopHint()+"\n保存并停止原任务后再结束接手。此操作不会关闭应用。")
            return
        }
        if busy {
            let m=row["native"] as? Bool == true ? "请先保存并退出这个项目的 Cage 终端，再刷新。" :
                (phase=="waiting" || phase=="starting" ? "正在打开终端，请稍候。不会自动发送任务。" :
                "切换前，请在原会话粘贴收尾语并退出。若额度用完，直接退出后补写下一步。")
            tell(m,.secondaryLabelColor);return
        }
        if selected=="claude" && !healthy{tell("请先在 Cage 解锁并检查项目绑定及网络。也可选择 Codex 或 Gemini。",.systemOrange);return}
        if unknown{tell("无法核实 Cage 是否占用。确认旧会话已停止写入后再继续。",.systemOrange);return}
        if phase=="failed"{tell(row["error"] as? String ?? "请核对客户端状态。",.systemOrange);return}
        if phase=="expired"{tell("终端未在 45 秒内打开，请重试。",.systemOrange);return}
        if phase=="aborted" || phase=="interrupted"{tell("上次客户端未正常退出，请先核对已保存的进度。",.systemOrange);return}
        if dirty && field.stringValue.isEmpty {tell("保存后将清空临时补记，保留进度正文。",.systemOrange);return}
        if phase=="unchanged" && !dirty{tell("上次会话未更新进度。额度中断时可在「下一步」补写一句。");return}
        if desktop{
            tell(desktopHint()+"\n请先停止其他窗口的写入。添加文件只复制到项目，不自动发给模型。")
            return
        }
        tell(selected=="gemini" ? "首次使用请自行审阅数据授权。打开后粘贴接手语，确认后再发送。" :
             "打开前请停止其他窗口的写入。可复制接手语，到新会话粘贴发送。")
    }
    func controls(){
        let free=valid && !busy && !loading
        picker.isEnabled = !loading && picker.numberOfItems>0
        refresh.isEnabled = !loading
        create.isEnabled = !loading
        folder.isEnabled = !loading && !current.isEmpty
        if field.isEditable != free {field.isEditable=free;field.isSelectable=free}
        counter.stringValue="\(field.stringValue.unicodeScalars.count) / 180 字"
        let ok=field.stringValue.unicodeScalars.count<=180
        counter.textColor=ok ? .secondaryLabelColor:.systemRed
        save.isEnabled=free && dirty && ok
        for (i,b) in choices.enumerated(){
            b.isEnabled=free
            b.state=members[i]==selected ? .on:.off;b.needsDisplay=true
        }
        let use=titleFor(selected)
        detail.stringValue=selected=="" ? "" : selected==ownerID ? "继续使用 "+use:titleFor(ownerID)+"   →   "+use
        mode.isEnabled=free
        front.isHidden = !held;front.isEnabled = held && !loading && (ownerID != "claude" || healthy)
        files.isEnabled = (free || held) && !loading && (row["warning"] as? String ?? "").isEmpty
        bind.isHidden = held || row["canBind"] as? Bool != true;bind.isEnabled=free
        launch.title=busy ? "等待原会话退出" : (dirty ? "保存并":"")+(selected==ownerID ? "打开 ":"交给 ")+use
        if !valid{launch.title="打开客户端"}
        if held{launch.title="结束桌面接手"}
        launch.needsDisplay=true
        launch.isEnabled=(held && !loading) || (free && ok && members.contains(selected) && (selected != "claude" || healthy))
        startCopy.isEnabled=valid;closeCopy.isEnabled=valid
        tasks.isEnabled=valid && !loading
        papers.isEnabled = !loading
    }
    func controlTextDidChange(_ obj:Notification){controls();hint()}
    @objc func changeMode(){controls();hint()}
    @objc func choose(_ b:NSButton){
        selected=members[b.tag];controls();hint()
    }
    @objc func taskDialog(){
        guard valid && !loading else{return}
        modal=true;defer{modal=false}
        let who=held ? ownerID:(selected.isEmpty ? ownerID:selected)
        let data=bridge(["action":"options"])
        guard let modes=data["modes"] as? [String],let chat=data["chatModes"] as? [String]
            else{tell(unavailable,.systemRed);return}
        let dialog=TaskDialog(who:who,modes:modes,chatModes:chat)
        guard dialog.alert.runModal() == .alertFirstButtonReturn else{return}
        let out=bridge(dialog.request)
        guard let text=out["prompt"] as? String else{tell("未生成指令，请刷新后重试。",.systemOrange);return}
        let pb=NSPasteboard.general
        pb.prepareForNewContents(with:.currentHostOnly)
        guard pb.setString(dialog.message(text),forType:.string) else{tell("未复制，请重试。",.systemOrange);return}
        tell("已复制 · "+(dialog.policy.titleOfSelectedItem ?? "")+"。在 "+titleFor(who)+" 的同一项目中粘贴，核对任务后发送。",.systemGreen)
    }
    @objc func paperDialog(){
        guard !loading else{return}
        modal=true;defer{modal=false}
        let dialog=NSAlert()
        dialog.messageText="检索公开文献"
        dialog.informativeText="本机将把下面的关键词发送给 Europe PMC 和 Crossref，每处最多 15 条。不要输入患者信息或保密内容。不读取项目，不调用模型。"
        let input=MemoField(frame:NSRect(x:0,y:0,width:370,height:28))
        input.placeholderString="例如  language model tool use"
        input.isEditable=true;input.isSelectable=true;input.usesSingleLineMode=true
        dialog.accessoryView=input
        dialog.addButton(withTitle:"发送关键词并检索")
        dialog.addButton(withTitle:"取消")
        dialog.window.initialFirstResponder=input
        guard dialog.runModal() == .alertFirstButtonReturn else{return}
        let query=input.stringValue.trimmingCharacters(in:.whitespacesAndNewlines)
        guard !query.isEmpty else{tell("未输入关键词，没有发送。");return}
        let name=current,token=session
        tell("正在检索公开题录，完成后可预览并选择是否导入。")
        update(["action":"literature","query":query]){[self] out in
            if let e=out["problem"] as? String{tell(e,.systemOrange);return}
            guard let file=out["file"] as? String,let n=out["count"] as? Int,let report=out["report"] as? String else{tell(unavailable);return}
            let url=URL(fileURLWithPath:file)
            NSWorkspace.shared.activateFileViewerSelecting([url])
            tell(report+"。合并后 \(n) 条，未读全文。已在 Finder 显示 CSV 和 RIS。",.systemGreen)
            if name==current && token==session && files.isEnabled && window.isVisible {
                if confirm("导入候选题录到「"+name+"」？",report+"。CSV 包含检索词和 \(n) 条题录。导入后项目内所有助手均可读取。取消则只保存在本机。","导入 CSV"){importFiles([url])}
            }
        }
    }
    @objc func copyWords(_ sender:NSButton){
        let pb=NSPasteboard.general
        pb.clearContents()
        pb.setString(sender === closeCopy ? finishWords:launchWords,forType:.string)
        tell(sender===closeCopy ? "已复制。粘贴给原会话，请它整理进度后退出。":"已复制。粘贴到新会话并发送即可继续，未复制项目内容。",.systemGreen)
    }
    func confirm(_ title:String,_ body:String,_ yes:String)->Bool{
        modal=true;defer{modal=false}
        let alert=NSAlert();alert.messageText=title;alert.informativeText=body
        alert.addButton(withTitle:yes);alert.addButton(withTitle:"取消")
        return alert.runModal() == .alertFirstButtonReturn
    }
    func discardOK()->Bool{ !dirty || confirm("放弃未保存的下一步？","若要保留，请先点「仅保存」。","放弃") }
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
        if !keep{tell("正在读取项目状态…")}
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
        let phaseText=["waiting":"等待终端","starting":"启动检查中","running":"客户端已打开","unchanged":"进度未变","updated":"进度已更新","saved":"已保存","aborted":"异常退出","failed":"启动失败","interrupted":"会话已断开","expired":"请求已过期"]
        var desc=busy ? "接手中":unknown ? "占用待核实":"可接手"
        if held{desc="桌面接手中"}
        else if other{desc="Cage 终端占用"}
        else if let s=phaseText[phase]{desc=s+(!busy && !unknown ? "  ·  可接手":"")}
        let who=busy ? (row["who"] as? String ?? ownerID) : ownerID
        owner.stringValue=valid ? (other ? "主写标记 "+fn:(busy ? titleFor(who):"主写 "+fn))+"   ·   "+desc : "等待选择项目"
        status.stringValue = healthy ? "●   Cage 检查通过" : valid ? (row["bound"] as? Bool == true ? "Cage 未就绪":"Cage 未绑定"):""
        status.textColor=healthy ? .systemGreen:.systemOrange
        let ts=row["modified"] as? Double ?? 0
        age.stringValue=valid ? "文件更新于  "+timeString(ts,"M/d HH:mm:ss"):""
        let initial=row["initial"] as? Bool == true
        var s=row["body"] as? String ?? ""
        if initial{s="尚未记录任务\n\n在下方写下一步，或直接打开客户端开始工作。\n接手时只读取已保存的进度和相关文件。"}
        if s.hasPrefix("# 进度\n"){s=String(s.dropFirst("# 进度\n".count))}
        field.stringValue=row["memo"] as? String ?? ""
        next.stringValue=initial ? "接下来做什么" : "下一步补记（优先）"
        if initial && !field.stringValue.isEmpty{s="已记录下一步，等待第一次执行。\n\n任务完成后，请让当前模型更新 PROGRESS.md。"}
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
            guard let path=result["path"] as? String else{tell("无法定位项目目录。",.systemRed);return}
            NSWorkspace.shared.open(URL(fileURLWithPath:path))
        }
    }
    @objc func newProject(){
        guard discardOK() else{return}
        modal=true;defer{modal=false}
        let a=NSAlert();a.messageText="新建共享项目"
        a.informativeText="仅在「共享项目」下创建并向 Cage 登记这个空白子目录。名称可含中文、字母、数字、空格、短横线或下划线。"
        let n=NSTextField(frame:NSRect(x:0,y:0,width:300,height:26));n.placeholderString="项目名称"
        a.accessoryView=n;a.window.initialFirstResponder=n
        a.addButton(withTitle:"新建并登记");a.addButton(withTitle:"取消")
        if a.runModal() == .alertFirstButtonReturn {createOrBind("create",n.stringValue)}
    }
    @objc func rebind(){
        if confirm("登记「"+current+"」？","只会尝试绑定该项目的空白目录。","登记"){createOrBind("bind",current)}
    }
    func createOrBind(_ action:String,_ name:String){
        tell("正在登记…")
        update(["action":action,"name":name]){[self] out in
            if let problem=out["problem"] as? String {
                if dirty{tell(problem,.systemOrange)}else{load("",notice:problem)}
            }else{load(name,notice:"已登记。写下一步，或直接选择客户端。")}
        }
    }
    @objc func saveOnly(){submit("save")}
    @objc func openClient(){
        if !held{submit(desktop ? "desktop":"launch");return}
        guard confirm("结束「"+current+"」的桌面接手？","请先保存文件并停止 "+titleFor(ownerID)+" 中的任务。仅解除接手占用，不会关闭窗口或停止模型。","已停止写入，结束接手") else{return}
        update(["action":"release","name":current,"session":session,"stopped":true]){[self] out in
            if let s=out["problem"] as? String{tell(s,.systemOrange);return}
            load(current)
        }
    }
    @objc func bringBack(){
        update(["action":"front","session":session,"name":current]){[self] out in
            if let s=out["problem"] as? String{tell(s,.systemOrange)}else{hint()}
        }
    }
    @objc func addFiles(){
        modal=true;defer{modal=false}
        let picker=NSOpenPanel()
        picker.canChooseDirectories=false;picker.canChooseFiles=true
        picker.allowsMultipleSelection=true;picker.resolvesAliases=false
        picker.title="向「"+current+"」添加资料"
        picker.message="仅复制选中的文档、表格或图片到「"+current+"/资料」，在 Cage 中可见。请先移除凭据和敏感元数据。不会自动上传至对话。"
        picker.prompt="复制到项目"
        guard picker.runModal() == .OK else{return}
        importFiles(picker.urls)
    }
    func importFiles(_ urls:[URL]){
        guard !urls.isEmpty else{return}
        tell("正在复制到本项目的资料目录…")
        update(["action":"add","name":current,"session":session,"paths":urls.map{$0.path}]){[self] out in
            if let s=out["problem"] as? String{tell(s,.systemOrange);return}
            let n=(out["files"] as? [String] ?? []).count
            let skipped=out["skipped"] as? Int ?? 0
            let extra=skipped>0 ? "已跳过 "+String(skipped)+" 个。"+(out["reason"] as? String ?? "") : "点「打开目录」进入资料，按空格预览。"
            tell("已复制 "+String(n)+" 个文件到「资料」。"+extra,skipped==0 ? .systemGreen:.systemOrange)
        }
    }
    func submit(_ action:String){
        if unknown && !confirm("无法核实 Cage 占用情况","请确认旧会话已退出，其他窗口已停止写入。","已停止，继续"){return}
        let name=current
        let req:Obj=["action":action,"name":name,"who":selected,"memo":field.stringValue,"rev":row["rev"] as? String ?? "","unknown":unknown]
        tell(action=="save" ? "正在保存…":"正在检查写入状态…")
        update(req){[self] result in
            if let e=result["problem"] as? String{tell(e,.systemOrange);return}
            if action=="desktop"{load(name);return}
            if action=="save"{load(name,notice:"已保存到 PROGRESS.md，没有调用模型。",keep:true);return}
            guard let key=result["key"] as? String,key.count==32,key.allSatisfy({$0.isHexDigit}) else{tell(unavailable,.systemOrange);return}
            let script=root.appendingPathComponent("var/handoff/.panel/"+key+".command")
            if NSWorkspace.shared.open(script) {
                load(name,keep:true)
            } else {
                update(["action":"cancel","name":name,"key":key]){_ in self.load(name)}
            }
        }
    }
}
