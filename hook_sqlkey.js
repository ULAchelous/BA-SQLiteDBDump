// 在 0x1E68768 (MOV X1, X0) onEnter 读 X0

var HOOK_RVA = 0x1E68768;

function hookWhenReady() {
    var m = Process.findModuleByName("libil2cpp.so");
    if (!m) { setTimeout(hookWhenReady, 1000); return; }
    var addr = m.base.add(HOOK_RVA);
    console.log("[+] Hooking @ " + addr);

    Interceptor.attach(addr, {
        onEnter: function() {
            var x0 = this.context.x0;
            console.log("\n[X0] = " + x0);

            try {
                console.log("[*] Try to read Arg2(X0)")
                var len = x0.add(0x18).readU32();
                console.log("\n[len @+0x18] = " + len);
                if (len > 0 && len <= 128) {
                    var hex = "";
                    for (var i = 0; i < len; i++) {
                        hex += ("0" + x0.add(0x20).add(i).readU8().toString(16)).slice(-2);
                    }
                    console.log("[hex @+0x20] = " + hex);
                }
            } catch(e) {
                console.log("[-] Read error: " + e);
            }

            console.log("[*] Done.")
        }
    });

    console.log("[*] Ready. Login BA.\n");
    console.log("[*] Waiting for the function call")
}

hookWhenReady();