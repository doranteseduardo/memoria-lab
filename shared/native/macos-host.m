// Native AppKit UI shared by Rust and Eskiu. No WebKit, browser, HTML or JavaScript.
#import <Cocoa/Cocoa.h>
#include "lab.h"
#include <stdio.h>
#include <stdlib.h>
const char *lab_simulate(const int *refs,int count,int capacity,int policy,int steps);
static NSArray *decode(const char *text,NSString *key){
    if(!text)return @[];NSData *data=[[NSString stringWithUTF8String:text] dataUsingEncoding:NSUTF8StringEncoding];
    NSDictionary *v=[NSJSONSerialization JSONObjectWithData:data options:0 error:nil];return v[key]?:@[];
}
static NSDictionary *snapshot(void){NSData *data=[[NSString stringWithUTF8String:lab_dispatch("snapshot",64,25)] dataUsingEncoding:NSUTF8StringEncoding];return [NSJSONSerialization JSONObjectWithData:data options:0 error:nil];}
static NSTextField *label(NSString *text,CGFloat size,BOOL bold){NSTextField *v=[NSTextField wrappingLabelWithString:text];v.font=bold?[NSFont boldSystemFontOfSize:size]:[NSFont systemFontOfSize:size];v.textColor=[NSColor colorWithRed:.09 green:.2 blue:.25 alpha:1];return v;}
@interface LabDelegate:NSObject<NSApplicationDelegate,NSWindowDelegate,NSTableViewDataSource,NSTableViewDelegate,NSTextFieldDelegate>
@property NSWindow *window;
@property NSStackView *simPanel,*realPanel;
@property NSPopUpButton *preset,*policy,*capacity,*mib;
@property NSTextField *trace,*summary,*frames,*tlb,*explanation,*error,*realStats,*realStatus;
@property NSTableView *table,*realTable;
@property NSArray *rows;
@property NSMutableArray *measurements;
@property NSInteger position;
@property NSTimer *timer,*benchTimer;
@property NSButton *play;
@property NSString *title;
@property int benchStage;
@end
@implementation LabDelegate
- (NSButton*)button:(NSString*)title action:(SEL)action {NSButton *b=[NSButton buttonWithTitle:title target:self action:action];b.bezelStyle=NSBezelStyleRounded;return b;}
- (NSStackView*)row:(NSArray*)views {NSStackView *s=[NSStackView stackViewWithViews:views];s.orientation=NSUserInterfaceLayoutOrientationHorizontal;s.spacing=12;s.alignment=NSLayoutAttributeCenterY;return s;}
- (NSPopUpButton*)popup:(NSArray*)titles action:(SEL)action {NSPopUpButton *p=[NSPopUpButton new];[p addItemsWithTitles:titles];p.target=self;p.action=action;return p;}
- (NSScrollView*)tableWith:(NSArray*)columns real:(BOOL)real {
    NSTableView *table=[NSTableView new];table.dataSource=self;table.delegate=self;table.rowHeight=30;table.usesAlternatingRowBackgroundColors=YES;
    for(NSString *title in columns){NSTableColumn *c=[[NSTableColumn alloc] initWithIdentifier:title];c.title=title;c.width=[title containsString:@"Marcos"]?250:125;[table addTableColumn:c];}
    NSScrollView *scroll=[NSScrollView new];scroll.documentView=table;scroll.hasVerticalScroller=YES;scroll.hasHorizontalScroller=YES;
    [scroll.heightAnchor constraintEqualToConstant:240].active=YES;
    if(real)self.realTable=table;else self.table=table;return scroll;
}
- (void)applicationDidFinishLaunching:(NSNotification*)notification {
    self.measurements=[NSMutableArray new];self.rows=@[];
    self.window=[[NSWindow alloc] initWithContentRect:NSMakeRect(0,0,1180,820) styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskResizable|NSWindowStyleMaskMiniaturizable backing:NSBackingStoreBuffered defer:NO];self.window.title=self.title;self.window.delegate=self;self.window.minSize=NSMakeSize(1180,820);
    NSView *root=[NSView new];root.wantsLayer=YES;root.layer.backgroundColor=[NSColor colorWithRed:.96 green:.975 blue:.98 alpha:1].CGColor;self.window.contentView=root;
    NSStackView *stack=[NSStackView new];stack.orientation=NSUserInterfaceLayoutOrientationVertical;stack.spacing=18;stack.alignment=NSLayoutAttributeLeading;stack.translatesAutoresizingMaskIntoConstraints=NO;[root addSubview:stack];
    [NSLayoutConstraint activateConstraints:@[[stack.leadingAnchor constraintEqualToAnchor:root.leadingAnchor constant:32],[stack.trailingAnchor constraintEqualToAnchor:root.trailingAnchor constant:-32],[stack.topAnchor constraintEqualToAnchor:root.topAnchor constant:28]]];
    NSSegmentedControl *tabs=[NSSegmentedControl segmentedControlWithLabels:@[@"Paginación",@"Memoria real"] trackingMode:NSSegmentSwitchTrackingSelectOne target:self action:@selector(tab:)];tabs.selectedSegment=0;[stack addArrangedSubview:tabs];
    self.simPanel=[NSStackView new];self.simPanel.orientation=NSUserInterfaceLayoutOrientationVertical;self.simPanel.alignment=NSLayoutAttributeLeading;self.simPanel.spacing=16;
    [stack addArrangedSubview:self.simPanel];[self.simPanel.widthAnchor constraintEqualToAnchor:stack.widthAnchor].active=YES;
    self.preset=[self popup:@[@"Ejercicio de clase",@"Anomalía de Belady",@"Localidad",@"Conjunto de trabajo excesivo"] action:@selector(presetChanged:)];
    self.policy=[self popup:@[@"FIFO",@"LRU",@"Óptimo",@"Reloj"] action:@selector(configChanged:)];
    self.capacity=[self popup:@[@"1",@"2",@"3",@"4",@"5",@"6",@"7",@"8"] action:@selector(configChanged:)];[self.capacity selectItemAtIndex:2];
    [self.simPanel addArrangedSubview:[self row:@[label(@"Escenario",14,NO),self.preset,label(@"Política",14,NO),self.policy,label(@"Marcos",14,NO),self.capacity,label(@"TLB: 2 entradas / LRU",14,NO)]]];
    self.trace=[NSTextField textFieldWithString:@"1, 2, 3, 1, 4, 2, 5"];self.trace.font=[NSFont monospacedSystemFontOfSize:16 weight:NSFontWeightRegular];self.trace.delegate=self;
    // Keep editing and selection, without the bitmap-based AppKit focus halo.
    self.trace.focusRingType=NSFocusRingTypeNone;
    [self.simPanel addArrangedSubview:self.trace];[self.trace.widthAnchor constraintEqualToAnchor:self.simPanel.widthAnchor].active=YES;
    self.play=[self button:@"Reproducir" action:@selector(playPause:)];
    [self.simPanel addArrangedSubview:[self row:@[[self button:@"Siguiente acceso" action:@selector(step:)],self.play,[self button:@"Reiniciar" action:@selector(configChanged:)],[self button:@"Exportar CSV" action:@selector(export:)]]]];
    self.summary=label(@"",18,YES);self.frames=label(@"",21,YES);self.tlb=label(@"",15,NO);self.explanation=label(@"",15,NO);
    [self.simPanel addArrangedSubview:self.summary];[self.simPanel addArrangedSubview:self.frames];[self.simPanel addArrangedSubview:self.tlb];[self.simPanel addArrangedSubview:self.explanation];
    NSScrollView *table=[self tableWith:@[@"Acceso",@"Página",@"TLB",@"RAM",@"Sale",@"Marcos tras el acceso"] real:NO];[self.simPanel addArrangedSubview:table];[table.widthAnchor constraintEqualToAnchor:self.simPanel.widthAnchor].active=YES;
    [self.simPanel addArrangedSubview:label(@"Modelo de paginación. Reloj pone R=1 en cada acceso y avanza tras insertar. El conjunto de trabajo usa las últimas 5 referencias.",13,NO)];
    self.realPanel=[NSStackView new];self.realPanel.orientation=NSUserInterfaceLayoutOrientationVertical;self.realPanel.alignment=NSLayoutAttributeLeading;self.realPanel.spacing=20;
    [stack addArrangedSubview:self.realPanel];[self.realPanel.widthAnchor constraintEqualToAnchor:stack.widthAnchor].active=YES;self.realPanel.hidden=YES;
    [self.realPanel addArrangedSubview:label(@"Reserva y escritura de memoria",21,YES)];
    self.mib=[self popup:@[@"16",@"64",@"128",@"256"] action:nil];[self.mib selectItemAtIndex:1];
    [self.realPanel addArrangedSubview:[self row:@[label(@"Región MiB",14,NO),self.mib,[self button:@"Reservar anónima" action:@selector(reserve:)],[self button:@"Mapear archivo privado" action:@selector(file:)],[self button:@"Escribir 25 %" action:@selector(touch25:)],[self button:@"Escribir 100 %" action:@selector(touch100:)],[self button:@"Liberar" action:@selector(releaseRegion:)],[self button:@"Medir" action:@selector(sample:)]]]];
    self.realStats=label(@"",20,YES);self.realStatus=label(@"",14,NO);[self.realPanel addArrangedSubview:self.realStats];[self.realPanel addArrangedSubview:self.realStatus];
    NSScrollView *realTable=[self tableWith:@[@"Etapa",@"Reservado MiB",@"Residente MiB",@"RSS principal MiB",@"Fallos",@"Page-ins"] real:YES];[self.realPanel addArrangedSubview:realTable];[realTable.widthAnchor constraintEqualToAnchor:self.realPanel.widthAnchor].active=YES;
    [self.realPanel addArrangedSubview:label(@"RSS muestra el proceso principal. El benchmark suma los auxiliares. El tamaño virtual incluye las reservas del runtime. Los fallos y page-ins se cuentan desde el inicio del proceso. mincore consulta la residencia actual.",14,NO)];
    [self.realPanel addArrangedSubview:label(@"El archivo temporal usa MAP_PRIVATE y copy-on-write. Se escribe un byte por página del SO. Límite de reserva: 256 MiB. Liberar devuelve la región con munmap.",14,NO)];
    self.error=label(@"",14,YES);self.error.textColor=NSColor.systemRedColor;[stack addArrangedSubview:self.error];
    [self configChanged:nil];[self.window center];[self.window makeKeyAndOrderFront:nil];[NSApp activateIgnoringOtherApps:YES];
    [self.window makeFirstResponder:nil];
    if(getenv("LAB_BENCHMARK")){self.benchStage=-1;self.benchTimer=[NSTimer scheduledTimerWithTimeInterval:2.5 target:self selector:@selector(bench:) userInfo:nil repeats:YES];}
}
- (void)pause { [self.timer invalidate];self.timer=nil;self.play.title=@"Reproducir"; }
- (void)tab:(NSSegmentedControl*)sender {[self pause];self.simPanel.hidden=sender.selectedSegment==1;self.realPanel.hidden=sender.selectedSegment==0;if(!self.realPanel.hidden)[self sample:nil];}
- (void)presetChanged:(id)sender {
    NSArray *traces=@[@"1, 2, 3, 1, 4, 2, 5",@"1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5",@"1, 2, 1, 2, 1, 2, 1, 2, 3, 4, 3, 4",@"1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6"];
    self.trace.stringValue=traces[self.preset.indexOfSelectedItem];[self configChanged:nil];
}
- (void)controlTextDidChange:(NSNotification*)notification {[self configChanged:nil];}
- (void)configChanged:(id)sender {
    [self pause];self.position=0;self.error.stringValue=@"";
    NSArray *parts=[self.trace.stringValue componentsSeparatedByCharactersInSet:[NSCharacterSet characterSetWithCharactersInString:@", \t\n"]];int refs[256];int count=0;
    for(NSString *part in parts){if(!part.length)continue;NSScanner *s=[NSScanner scannerWithString:part];int p;if(count==256||![s scanInt:&p]||!s.isAtEnd||p<0||p>255){self.error.stringValue=@"Usa hasta 256 referencias de 0 a 255.";self.rows=@[];[self draw];return;}refs[count++]=p;}
    if(!count){self.error.stringValue=@"Escribe una cadena de referencias.";self.rows=@[];}else self.rows=decode(lab_simulate(refs,count,(int)self.capacity.indexOfSelectedItem+1,(int)self.policy.indexOfSelectedItem,count),@"rows");[self draw];
}
- (void)step:(id)sender {if(self.position<self.rows.count)self.position++;[self draw];if(self.position>=self.rows.count)[self pause];}
- (void)playPause:(id)sender {if(self.timer){[self pause];return;}if(self.position>=self.rows.count)return;self.play.title=@"Pausar";self.timer=[NSTimer scheduledTimerWithTimeInterval:.65 target:self selector:@selector(step:) userInfo:nil repeats:YES];}
- (NSString*)pages:(NSArray*)values {NSMutableArray *v=[NSMutableArray new];for(id n in values)[v addObject:n==NSNull.null?@"-":[NSString stringWithFormat:@"P%@",n]];return [v componentsJoinedByString:@"  /  "];}
- (void)draw {
    NSDictionary *r=self.position?self.rows[self.position-1]:nil;
    self.summary.stringValue=[NSString stringWithFormat:@"%ld / %lu accesos     Fallos: %@     Aciertos RAM: %ld     Fallos TLB: %@     Trabajo Δ=5: %@",self.position,self.rows.count,r[@"faults"]?:@0,self.position-[r[@"faults"] integerValue],r[@"tlbMisses"]?:@0,r[@"workingSet"]?:@0];
    self.frames.stringValue=[NSString stringWithFormat:@"RAM / %@",r?[self pages:r[@"frames"]]:@"Marcos vacíos"];
    self.tlb.stringValue=[NSString stringWithFormat:@"TLB / %@%@",r?[self pages:r[@"tlb"]]:@"Vacía",self.policy.indexOfSelectedItem==3&&r?[NSString stringWithFormat:@"    R=%@ / siguiente manecilla M%@",r[@"bits"],r[@"hand"]]:@""];
    self.explanation.stringValue=r?[NSString stringWithFormat:@"P%@: %@. TLB: %@.%@",r[@"page"],[r[@"hit"] boolValue]?@"acierto en RAM":@"fallo de página",[r[@"tlbHit"] boolValue]?@"acierto":@"fallo",![r[@"tlbHit"] boolValue]&&[r[@"hit"] boolValue]?@" La página ya estaba en RAM.":@""]:@"Avanza un acceso para observar la traducción y el reemplazo.";
    [self.table reloadData];
}
- (NSInteger)numberOfRowsInTableView:(NSTableView*)table {return table==self.table?self.position:self.measurements.count;}
- (NSView*)tableView:(NSTableView*)table viewForTableColumn:(NSTableColumn*)column row:(NSInteger)index {
    NSArray *values;
    if(table==self.table){NSDictionary *r=self.rows[index];values=@[@(index+1),r[@"page"],[r[@"tlbHit"] boolValue]?@"Acierto":@"Fallo",[r[@"hit"] boolValue]?@"Acierto":@"Fallo",r[@"victim"]==NSNull.null?@"-":r[@"victim"],[self pages:r[@"frames"]]];}
    else {NSDictionary *r=self.measurements[index];values=@[r[@"stage"],[NSString stringWithFormat:@"%.2f",[r[@"reserved"] doubleValue]/1048576],[NSString stringWithFormat:@"%.2f",[r[@"residentRegion"] doubleValue]/1048576],[NSString stringWithFormat:@"%.2f",[r[@"rssMain"] doubleValue]/1048576],r[@"faults"],r[@"pageins"]];}
    return label([values[[table.tableColumns indexOfObject:column]] description],14,NO);
}
- (void)measure:(NSString*)cmd percent:(int)percent {
    const char *reply=lab_dispatch(cmd.UTF8String,self.mib.titleOfSelectedItem.intValue,percent);
    NSData *data=[[NSString stringWithUTF8String:reply] dataUsingEncoding:NSUTF8StringEncoding];NSMutableDictionary *r=[[NSJSONSerialization JSONObjectWithData:data options:0 error:nil] mutableCopy];
    if(r[@"error"]){self.error.stringValue=r[@"error"];return;}
    if(![r[@"metricsOk"] boolValue]||![r[@"residencyOk"] boolValue]){self.error.stringValue=@"No fue posible medir todas las métricas.";return;}
    self.error.stringValue=@"";r[@"stage"]=cmd;[self.measurements addObject:r];
    self.realStats.stringValue=[NSString stringWithFormat:@"Reservada %.2f MiB    Tocada %.2f MiB    Residente %.2f MiB    RSS principal %.2f MiB",[r[@"reserved"] doubleValue]/1048576,[r[@"touched"] doubleValue]/1048576,[r[@"residentRegion"] doubleValue]/1048576,[r[@"rssMain"] doubleValue]/1048576];
    self.realStatus.stringValue=[NSString stringWithFormat:@"PID %@ / Página %@ bytes / Virtual principal %.2f MiB / %@",r[@"pid"],r[@"pageSize"],[r[@"virtualMain"] doubleValue]/1048576,cmd];[self.realTable reloadData];
}
- (void)reserve:(id)sender {[self measure:@"reserve" percent:25];}
- (void)file:(id)sender {[self measure:@"file" percent:25];}
- (void)touch25:(id)sender {[self measure:@"touch" percent:25];}
- (void)touch100:(id)sender {[self measure:@"touch" percent:100];}
- (void)releaseRegion:(id)sender {[self measure:@"release" percent:25];}
- (void)sample:(id)sender {[self measure:@"snapshot" percent:25];}
- (void)export:(id)sender {
    NSSavePanel *panel=[NSSavePanel savePanel];panel.nameFieldStringValue=@"memoria-lab-traza.csv";
    if([panel runModal]!=NSModalResponseOK)return;
    NSMutableString *csv=[NSMutableString stringWithString:@"acceso,pagina,tlb_acierto,ram_acierto,victima,marcos,fallos_acumulados\n"];
    for(NSInteger i=0;i<self.position;i++){NSDictionary *r=self.rows[i];[csv appendFormat:@"%ld,%@,%@,%@,%@,\"%@\",%@\n",i+1,r[@"page"],r[@"tlbHit"],r[@"hit"],r[@"victim"]==NSNull.null?@"":r[@"victim"],[self pages:r[@"frames"]],r[@"faults"]];}
    NSError *error=nil;[csv writeToURL:panel.URL atomically:YES encoding:NSUTF8StringEncoding error:&error];if(error)self.error.stringValue=error.localizedDescription;
}
- (NSDictionary*)proof {
    [self.preset selectItemAtIndex:1];[self.policy selectItemAtIndex:0];[self.capacity selectItemAtIndex:2];[self presetChanged:nil];while(self.position<self.rows.count)[self step:nil];int f3=[self.rows.lastObject[@"faults"] intValue];
    [self.capacity selectItemAtIndex:3];[self configChanged:nil];while(self.position<self.rows.count)[self step:nil];int f4=[self.rows.lastObject[@"faults"] intValue];
    [self.policy selectItemAtIndex:1];[self configChanged:nil];while(self.position<self.rows.count)[self step:nil];int l4=[self.rows.lastObject[@"faults"] intValue];
    [self.preset selectItemAtIndex:0];[self.policy selectItemAtIndex:0];[self.capacity selectItemAtIndex:2];[self presetChanged:nil];
    int rejected=0;for(NSString *cmd in @[@"touch",@"reserve",@"reserve"]){int n=rejected==1?257:0;const char *r=lab_dispatch(cmd.UTF8String,n,25);if(strstr(r,"error"))rejected++;}
    return @{@"fifo3":@(f3),@"fifo4":@(f4),@"lru4":@(l4),@"pass":@(f3==9&&f4==10&&l4==8),@"invalidRejected":@(rejected)};
}
- (void)bench:(id)sender {
    static NSDictionary *proof;self.benchStage++;
    NSArray *stages=@[@"idle",@"reserve",@"touch25",@"touch100",@"release",@"file",@"filetouch",@"filerelease",@"done"];
    if(self.benchStage==0)proof=[self proof];
    switch(self.benchStage){case 1:self.simPanel.hidden=YES;self.realPanel.hidden=NO;[self reserve:nil];break;case 2:[self touch25:nil];break;case 3:[self touch100:nil];break;case 4:[self releaseRegion:nil];break;case 5:[self file:nil];break;case 6:[self touch100:nil];break;case 7:[self releaseRegion:nil];break;}
    NSDictionary *record=@{@"stage":stages[self.benchStage],@"metrics":snapshot(),@"proof":proof,@"ui":@{@"focusRing":self.trace.focusRingType==NSFocusRingTypeNone?@"none":@"native",@"keyWindow":@(self.window.isKeyWindow),@"appActive":@(NSApp.isActive)}};NSData *line=[NSJSONSerialization dataWithJSONObject:record options:0 error:nil];printf("LAB_BENCH %s\n",[[[NSString alloc] initWithData:line encoding:NSUTF8StringEncoding] UTF8String]);fflush(stdout);
    if(self.benchStage==8){[self.benchTimer invalidate];self.benchTimer=nil;}
}
- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication*)sender{return YES;}
- (void)applicationWillTerminate:(NSNotification*)notification {[self pause];lab_dispatch("release",0,0);}
@end
int lab_run(const char *path,const char *title){
    @autoreleasepool {
        [NSApplication sharedApplication];NSApp.appearance=[NSAppearance appearanceNamed:NSAppearanceNameAqua];[NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
        NSMenu *menu=[NSMenu new];NSMenuItem *appItem=[NSMenuItem new];[menu addItem:appItem];NSMenu *sub=[NSMenu new];[sub addItemWithTitle:@"Quit Memoria Lab" action:@selector(terminate:) keyEquivalent:@"q"];appItem.submenu=sub;
        NSMenuItem *editItem=[[NSMenuItem alloc] initWithTitle:@"Edición" action:nil keyEquivalent:@""];
        NSMenu *edit=[[NSMenu alloc] initWithTitle:@"Edición"];
        [edit addItemWithTitle:@"Deshacer" action:@selector(undo:) keyEquivalent:@"z"];
        NSMenuItem *redo=[edit addItemWithTitle:@"Rehacer" action:@selector(redo:) keyEquivalent:@"z"];redo.keyEquivalentModifierMask=NSEventModifierFlagCommand|NSEventModifierFlagShift;
        [edit addItem:NSMenuItem.separatorItem];
        [edit addItemWithTitle:@"Cortar" action:@selector(cut:) keyEquivalent:@"x"];
        [edit addItemWithTitle:@"Copiar" action:@selector(copy:) keyEquivalent:@"c"];
        [edit addItemWithTitle:@"Pegar" action:@selector(paste:) keyEquivalent:@"v"];
        [edit addItemWithTitle:@"Seleccionar todo" action:@selector(selectAll:) keyEquivalent:@"a"];
        editItem.submenu=edit;[menu addItem:editItem];NSApp.mainMenu=menu;
        LabDelegate *delegate=[LabDelegate new];delegate.title=[NSString stringWithUTF8String:title];NSApp.delegate=delegate;[NSApp run];
    }return 0;
}
