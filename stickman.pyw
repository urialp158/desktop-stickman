import ctypes, math, random, tkinter as tk
from ctypes import wintypes

try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try: ctypes.windll.user32.SetProcessDPIAware()
    except Exception: pass

u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
tus = lambda vk: (u32.GetAsyncKeyState(vk) & 0x8000) != 0

def send_to(hwnd, msg, wp, lp):
    if not hwnd or not u32.IsWindow(hwnd): return 0
    res = ctypes.c_size_t(0)
    ok = u32.SendMessageTimeoutW(hwnd, msg, wp, lp, 0x0002, 30, ctypes.byref(res))
    return res.value if ok else 0

class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]

ekranlar = []
def _mon_cb(hm, hdc, lprc, lp):
    mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
    if u32.GetMonitorInfoW(hm, ctypes.byref(mi)):
        w, h = mi.rcMonitor.right - mi.rcMonitor.left, mi.rcMonitor.bottom - mi.rcMonitor.top
        if w > 100 and h > 100: ekranlar.append((mi.dwFlags, mi.rcMonitor.left, mi.rcMonitor.top, w, h))
    return True

u32.EnumDisplayMonitors(0, 0, ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)(_mon_cb), 0)
aktif_sayisi = u32.GetSystemMetrics(80)
ana = next((e for e in ekranlar if (e[0] & 1) != 0), ekranlar[0] if ekranlar else (1, 0, 0, 1920, 1080))
ikinci = [e for e in ekranlar if (e[0] & 1) == 0]
_, VX, VY, VW, VH = ikinci[0] if (aktif_sayisi >= 2 and len(ikinci) >= 1) else ana

def zemin_al(cx, cy):
    hm = u32.MonitorFromPoint(wintypes.POINT(int(cx + VX), int(cy + VY)), 2)
    mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
    if u32.GetMonitorInfoW(hm, ctypes.byref(mi)):
        return mi.rcWork.bottom - VY
    return VH - 40

class Masaustu:
    def __init__(self):
        self.simgeler, self.pencereler, self.gizli, self.konum = [], [], set(), {}
        self.hwnd = self._bul()

    def _bul(self):
        try:
            dv = u32.FindWindowExW(u32.FindWindowW("Progman", None), 0, "SHELLDLL_DefView", None)
            if not dv:
                def cb(h, lp):
                    d = u32.FindWindowExW(h, 0, "SHELLDLL_DefView", None)
                    if d: ctypes.cast(lp, ctypes.POINTER(ctypes.c_void_p)).contents.value = d; return False
                    return True
                res = ctypes.c_void_p(0)
                u32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), ctypes.byref(res))
                dv = res.value
            return u32.FindWindowExW(dv, 0, "SysListView32", None) if dv else 0
        except Exception: return 0

    def pencereleri_tara(self, kendi_hwnd):
        self.pencereler.clear()
        try:
            rc = wintypes.RECT(); dwm = getattr(ctypes.windll, "dwmapi", None)
            def cb(h, lp):
                if h == kendi_hwnd or not u32.IsWindowVisible(h) or u32.IsIconic(h): return True
                cloaked = ctypes.c_int(0)
                if dwm and dwm.DwmGetWindowAttribute(h, 14, ctypes.byref(cloaked), 4) == 0 and cloaked.value != 0: return True
                if u32.GetWindowTextLengthW(h) == 0: return True
                cls = ctypes.create_unicode_buffer(64); u32.GetClassNameW(h, cls, 64)
                if cls.value in ("Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Windows.UI.Core.CoreWindow"): return True
                if not (dwm and dwm.DwmGetWindowAttribute(h, 9, ctypes.byref(rc), 16) == 0): u32.GetWindowRect(h, ctypes.byref(rc))
                x1, y1, x2, y2 = rc.left - VX, rc.top - VY, rc.right - VX, rc.bottom - VY
                if x2 - x1 > 60 and y2 - y1 > 40: self.pencereler.append((x1 + 6, y1, x2 - 6, y2))
                return True
            u32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0)
        except Exception: pass

    def tara(self):
        self.simgeler.clear()
        if not self.hwnd or not u32.IsWindow(self.hwnd): self.hwnd = self._bul()
        if not self.hwnd: return
        try:
            org = wintypes.POINT(0, 0); u32.ClientToScreen(self.hwnd, ctypes.byref(org))
            dx, dy = org.x - VX, org.y - VY
            n = send_to(self.hwnd, 0x1004, 0, 0)
            if n <= 0: return
            pid = wintypes.DWORD(); u32.GetWindowThreadProcessId(self.hwnd, ctypes.byref(pid))
            hp = k32.OpenProcess(0x0038, False, pid.value)
            if not hp: return
            mem = k32.VirtualAllocEx(hp, None, 32, 0x1000, 0x04)
            if not mem: k32.CloseHandle(hp); return
            rc, pt = wintypes.RECT(), wintypes.POINT()
            for i in range(min(n, 60)):
                if i in self.gizli: continue
                rc.left = 0; k32.WriteProcessMemory(hp, mem, ctypes.byref(rc), 16, None)
                send_to(self.hwnd, 0x100E, i, mem); k32.ReadProcessMemory(hp, mem, ctypes.byref(rc), 16, None)
                send_to(self.hwnd, 0x1010, i, mem); k32.ReadProcessMemory(hp, mem, ctypes.byref(pt), 8, None)
                if rc.right - rc.left > 10 and pt.x > -200:
                    self.konum[i] = (pt.x, pt.y)
                    self.simgeler.append((i, rc.left + dx + 8, rc.top + dy + 4, rc.right + dx - 8, rc.bottom + dy - 8))
            k32.VirtualFreeEx(hp, mem, 0, 0x8000); k32.CloseHandle(hp)
        except Exception: pass

    def kir(self, idx):
        if self.hwnd and u32.IsWindow(self.hwnd):
            send_to(self.hwnd, 0x100F, idx, (-900 & 0xFFFF) | ((-900 & 0xFFFF) << 16))
            self.gizli.add(idx)

    def geri_getir(self):
        if not self.hwnd or not self.gizli or not u32.IsWindow(self.hwnd): self.gizli.clear(); return
        for idx in list(self.gizli):
            ox, oy = self.konum.get(idx, (20, 20))
            send_to(self.hwnd, 0x100F, idx, (ox & 0xFFFF) | ((oy & 0xFFFF) << 16))
        self.gizli.clear()
ms = Masaustu(); ms.tara()
root = tk.Tk(); root.overrideredirect(True); root.wm_attributes("-topmost", True)
BG = "#010101"; root.wm_attributes("-transparentcolor", BG); root.configure(bg=BG)
root.geometry(f"{VW}x{VH}+{VX}+{VY}")
cv = tk.Canvas(root, width=VW, height=VH, bg=BG, highlightthickness=0); cv.pack()
root.update_idletasks()
wh = u32.GetParent(root.winfo_id())
u32.SetWindowLongW(wh, -20, u32.GetWindowLongW(wh, -20) | 0x80000 | 0x20)

TUR, ARKA = "#FF6A00", "#D45200"
ESYA = ("cim","toprak","tas","kiriktas","tas_tugla","tugla","kuvars","obsidyen","kutuk","mese","ladin","hus","yaprak","cam","isiktasi","altin","elmas_blok","zumrut","kitaplik","kum","kar","buz","kapi","merdiven","balcik","yatak","sandik","tnt")
RENK = {"cim":("#7A5230","#3B2614"),"toprak":("#7A5230","#3B2614"),"tas":("#8A8A8A","#4A4A4A"),"kiriktas":("#757575","#383838"),"tas_tugla":("#7E7E7E","#3A3A3A"),"tugla":("#A84A3A","#CFCFCF"),"kuvars":("#F2EFE9","#B8B2A6"),"obsidyen":("#1E142B","#0B0612"),"kutuk":("#594026","#332211"),"mese":("#B8864B","#6E4B23"),"ladin":("#6B4827","#3D2713"),"hus":("#DFCE9E","#9C8D63"),"yaprak":("#3C8A28","#1F5212"),"cam":("#B8F2F8","#FFFFFF"),"isiktasi":("#FFF28C","#E6B84C"),"altin":("#FFD700","#B8860B"),"elmas_blok":("#4EE2EC","#20B2AA"),"zumrut":("#50C878","#2E8B57"),"kitaplik":("#B8864B","#C9342B"),"kum":("#E3D598","#B5A667"),"kar":("#FFFFFF","#CCEEFF"),"buz":("#8CD5FF","#56B4EB"),"balcik":("#73C949","#468C26"),"yatak":("#C82C2C","#FFFFFF"),"sandik":("#A87438","#4A3010")}
hotbar, slot, env_acik, BLOK = ["el", "mese", "tas_tugla", "kapi"], 0, False, 34
bloklar, parc = {}, []
x, y = VW // 2, zemin_al(VW // 2, VH // 2) - 38
vx = vy = adim = nefes = vur_t = kare = 0
yerde, yon, eb, sb, rgb, fb, imlec_tut = True, 1, False, False, False, False, False

def eklem(x0, y0, u, a, yn):
    rd = math.radians(a); return x0 + math.sin(rd) * u * yn, y0 + math.cos(rd) * u

def efekt(px, py, c, n=8):
    for _ in range(n): parc.append([px, py, random.uniform(-5, 5), random.uniform(-7, -1), c, 18])

def slot_kutu(x1, y1, x2, y2, secili=False, kilitli=False):
    cv.create_rectangle(x1, y1, x2, y2, fill="#7A7A7A" if kilitli else "#8B8B8B", outline="")
    cv.create_line(x1, y1, x2, y1, fill="#373737", width=2)
    cv.create_line(x1, y1, x1, y2, fill="#373737", width=2)
    cv.create_line(x1, y2, x2, y2, x2, y1, fill="#FFFFFF", width=2)
    if secili: cv.create_rectangle(x1-1, y1-1, x2+1, y2+1, outline="#FFF200", width=2)

def blok_ciz(x1, y1, x2, y2, t, mini=False):
    if t == "el": return
    w, h, wd = x2 - x1, y2 - y1, 1 if mini else 2
    if t == "kapi":
        cv.create_rectangle(x1+4, y1, x2-4, y2, fill="#9C6B30", outline="#4A3010", width=2)
        cv.create_rectangle(x1+7, y1+3, x2-7, y1+h//2-2, fill="#6E491E", outline="#4A3010")
        cv.create_oval(x2-10, y2-4, x2-6, y2, fill="#FFD700", outline="")
    elif t == "kapi_ust":
        cv.create_rectangle(x1+4, y1, x2-4, y2, fill="#9C6B30", outline="#4A3010", width=2)
        cv.create_rectangle(x1+8, y1+4, x2-8, y2-4, fill="#B8F2F8", outline="#4A3010")
    elif t in ("kapi_acik", "kapi_ust_acik"):
        cv.create_rectangle(x1+2, y1, x1+8, y2, fill="#6E491E", outline="#3D260C", width=1)
    elif t == "merdiven":
        cv.create_line(x1+5, y1, x1+5, y2, width=3, fill="#A67438"); cv.create_line(x2-5, y1, x2-5, y2, width=3, fill="#A67438")
        for s in range(4): cv.create_line(x1+5, y1+4+s*(h//4), x2-5, y1+4+s*(h//4), width=2.5, fill="#C99453")
    elif t == "tnt":
        cv.create_rectangle(x1, y1, x2, y2, fill="#D93829", outline="#7A1C14", width=wd)
        cv.create_rectangle(x1+1, y1+h//3, x2-1, y2-h//3, fill="#F2F2F2", outline="")
        if not mini: cv.create_text((x1+x2)//2, (y1+y2)//2, text="TNT", fill="#111", font=("Arial", 7, "bold"))
    else:
        f, o = RENK.get(t, ("#888", "#444")); cv.create_rectangle(x1, y1, x2, y2, fill=f, outline=o, width=wd)
        if t == "cim": cv.create_rectangle(x1, y1, x2, y1+max(4, h//4), fill="#55AA33", outline="")
        elif t in ("tas_tugla","mese","ladin","hus","tugla","kitaplik","yatak","sandik"): cv.create_line(x1, y1+h//2, x2, y1+h//2, fill=o, width=wd)
        elif t == "cam": cv.create_line(x1+4, y1+h-4, x1+w//2, y1+4, fill="#FFF", width=wd)

def uzuv(x0, y0, faz, yn, c, kol=False):
    aci = (-math.sin(faz)*60+5) if kol else (math.sin(faz)*47+5)
    buk = (45+max(0.0, -math.sin(faz))*50) if kol else (max(0.0, math.cos(faz-0.3))*85+8)
    u = 11 if kol else 14
    dx, dy = eklem(x0, y0, u, aci, yn); ex, ey = eklem(dx, dy, u, aci+(buk if kol else -buk), yn)
    cv.create_line(x0, y0, dx, dy, ex, ey, width=3.0 if kol else 3.3, fill=c, capstyle=tk.ROUND, joinstyle=tk.ROUND)
    return ex, ey
def tutma_kol(ox, oy, yn):
    dx, dy = ox + 9 * yn, oy - 3
    ex, ey = ox + 17 * yn, oy - 4
    cv.create_line(ox, oy, dx, dy, ex, ey, width=3.2, fill=TUR, capstyle=tk.ROUND, joinstyle=tk.ROUND)
    cv.create_oval(ex - 3, ey - 3, ex + 3, ey + 3, outline="#FFF200", width=1.5)
    return ex, ey

def yumruk_kol(ox, oy, ilerleme, yn):
    if ilerleme < 0.3:
        p = ilerleme / 0.3
        omuz_a, dirsek_a = -25 * p, 75 * p
    else:
        p = math.sin(((ilerleme - 0.3) / 0.7) * math.pi)
        omuz_a, dirsek_a = 88 * p, 12 * (1 - p)
    dx, dy = eklem(ox, oy, 11, omuz_a, yn)
    ex, ey = eklem(dx, dy, 11, omuz_a + dirsek_a, yn)
    cv.create_line(ox, oy, dx, dy, ex, ey, width=3.2, fill=TUR, capstyle=tk.ROUND, joinstyle=tk.ROUND)
    return ex, ey

def ciz():
    cv.delete("all")
    for (gx, gy), t in bloklar.items(): blok_ciz(gx*BLOK, gy*BLOK, (gx+1)*BLOK, (gy+1)*BLOK, t)
    for p in list(parc):
        p[0]+=p[2]; p[1]+=p[3]; p[3]+=0.4; p[5]-=1
        if p[5]<=0: parc.remove(p)
        else: cv.create_rectangle(p[0]-2, p[1]-2, p[0]+2, p[1]+2, fill=p[4], outline="")

    v_ilerleme = (10 - vur_t) / 10.0 if vur_t > 0 else 0
    if not yerde:
        ky, ox, oy, kx, kly = y-18, x+2*yon, y-8, x, y+12; kfx = ox+2*yon
        p = ((ox-10*yon,oy+6,ox-16*yon,oy-2),(ox+9*yon,oy-4,ox+14*yon,oy-13),(kx-8*yon,kly+11,kx-15*yon,kly+21),(kx+11*yon,kly+4,kx+6*yon,kly+16)) if vy<0 else ((ox-11*yon,oy-1,ox-17*yon,oy-9),(ox+11*yon,oy+1,ox+16*yon,oy-7),(kx-6*yon,kly+13,kx-9*yon,kly+25),(kx+9*yon,kly+11,kx+7*yon,kly+24))
        cv.create_line(ox, oy+2, *p[0], width=3.0, fill=ARKA, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        cv.create_line(kx, kly, *p[2], width=3.3, fill=ARKA, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        cv.create_line(kfx, ky+6, ox, oy, kx, kly, width=3.5, fill=TUR, capstyle=tk.ROUND)
        cv.create_oval(kfx-8, ky-8, kfx+8, ky+8, width=3.4, outline=TUR, fill=BG)
        cv.create_line(kx, kly, *p[3], width=3.3, fill=TUR, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        if imlec_tut: el_x, el_y = tutma_kol(ox, oy+2, yon)
        elif vur_t > 0: el_x, el_y = yumruk_kol(ox, oy+2, v_ilerleme, yon)
        else:
            cv.create_line(ox, oy+2, *p[1], width=3.0, fill=TUR, capstyle=tk.ROUND, joinstyle=tk.ROUND)
            el_x, el_y = p[1][2], p[1][3]
    elif abs(vx) > 0:
        sk = abs(math.sin(adim))*3.5; kx, kly, ox, oy = x, y+12-sk, x+5*yon, y-8-sk; kfx, ky = ox+2*yon, y-18-sk
        uzuv(ox, oy+2, adim+math.pi, yon, ARKA, True); uzuv(kx, kly, adim+math.pi, yon, ARKA)
        cv.create_line(kfx, ky+6, ox, oy, (ox+kx)/2-1.5*yon, (oy+kly)/2, kx, kly, width=3.5, fill=TUR, smooth=True, capstyle=tk.ROUND)
        cv.create_oval(kfx-8, ky-8, kfx+8, ky+8, width=3.4, outline=TUR, fill=BG)
        uzuv(kx, kly, adim, yon, TUR)
        if imlec_tut: el_x, el_y = tutma_kol(ox, oy+2, yon)
        elif vur_t > 0: el_x, el_y = yumruk_kol(ox, oy+2, v_ilerleme, yon)
        else: el_x, el_y = uzuv(ox, oy+2, adim, yon, TUR, True)
    else:
        np = math.sin(nefes); egim = (math.sin(v_ilerleme * math.pi) * 3.5 * yon) if vur_t > 0 else 0
        kx, kly, ox, oy, kfx, ky = x, y+12, x+egim, y-8+np, x+egim*1.2, y-18+np
        cv.create_line(kfx, ky+6, ox, oy, kx, kly, width=3.5, fill=TUR, capstyle=tk.ROUND)
        cv.create_oval(kfx-8, ky-8, kfx+8, ky+8, width=3.4, outline=TUR, fill=BG)
        cv.create_line(ox, oy+2, x-5*yon, oy+12, x-6*yon, oy+22, width=3.0, fill=ARKA, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        if imlec_tut: el_x, el_y = tutma_kol(ox, oy+2, yon)
        elif vur_t > 0: el_x, el_y = yumruk_kol(ox, oy+2, v_ilerleme, yon)
        else:
            el_x, el_y = x+9*yon, oy+13
            cv.create_line(ox, oy+2, x+5*yon, oy+10, el_x, el_y, width=3.0, fill=TUR, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        cv.create_line(kx, kly, x-3, kly+13, x-4, kly+26, width=3.3, fill=TUR, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        cv.create_line(kx, kly, x+3, kly+13, x+4, kly+26, width=3.3, fill=TUR, capstyle=tk.ROUND, joinstyle=tk.ROUND)

    esya = hotbar[slot]
    if esya != "el" and not imlec_tut: blok_ciz(el_x+6*yon-6, el_y-6, el_x+6*yon+6, el_y+6, esya, True)

    bx, by = x-52, y-60
    cv.create_rectangle(bx-3, by-3, bx+103, by+27, fill="#C6C6C6", outline="#373737", width=2)
    for i in range(4):
        x1 = bx+i*25
        slot_kutu(x1, by, x1+24, by+24, i==slot, i==0)
        blok_ciz(x1+5, by+5, x1+19, by+19, hotbar[i], True)
    if env_acik:
        ew, eh = 191, 134; ex, ey = x-ew//2, by-eh-8
        cv.create_rectangle(ex, ey, ex+ew, ey+eh, fill="#C6C6C6", outline="#373737", width=2)
        cv.create_line(ex+1, ey+1, ex+ew-1, ey+1, fill="#FFFFFF", width=2)
        cv.create_line(ex+1, ey+1, ex+1, ey+eh-1, fill="#FFFFFF", width=2)
        cv.create_text(ex+36, ey+11, text="Inventory", fill="#3F3F3F", font=("Arial", 8, "bold"))
        for i, e in enumerate(ESYA):
            ix, iy = ex+6+(i%7)*25, ey+22+(i//7)*25
            slot_kutu(ix, iy, ix+23, iy+23, False)
            blok_ciz(ix+4, iy+4, ix+19, iy+19, e, True)
firlat_t = firlat_vx = firlat_vy = 0

def firlat(mx, my):
    global imlec_tut, vur_t, firlat_t, firlat_vx, firlat_vy
    imlec_tut = False; vur_t = 10; firlat_t = 14
    firlat_vx, firlat_vy = yon * 32 + vx, -14
    efekt(mx, my, TUR, 6)

def tikla(mx, my, sag=False):
    global vur_t, slot
    bx, by = x-52, y-60
    if bx<=mx<=bx+100 and by<=my<=by+24: slot = min(3, int((mx-bx)//25)); return
    if env_acik:
        ew, eh = 191, 134; ex, ey = x-ew//2, by-eh-8
        if ex<=mx<=ex+ew and ey<=my<=ey+eh:
            ci, ri = int((mx-(ex+6))//25), int((my-(ey+22))//25)
            if 0<=ci<7 and 0<=ri<4 and ri*7+ci<len(ESYA):
                if slot == 0: slot = 1
                hotbar[slot] = ESYA[ri*7+ci]
            return
    gx, gy = int(mx//BLOK), int(my//BLOK)
    t_mevcut = bloklar.get((gx, gy))
    if not sag and t_mevcut in ("kapi", "kapi_ust", "kapi_acik", "kapi_ust_acik"):
        alt_y = gy if t_mevcut in ("kapi", "kapi_acik") else gy + 1
        acik_mi = bloklar.get((gx, alt_y)) == "kapi_acik"
        bloklar[(gx, alt_y)] = "kapi" if acik_mi else "kapi_acik"
        if bloklar.get((gx, alt_y - 1)) in ("kapi_ust", "kapi_ust_acik"):
            bloklar[(gx, alt_y - 1)] = "kapi_ust" if acik_mi else "kapi_ust_acik"
        vur_t = 8; return
    if not sag and t_mevcut == "sandik": efekt(mx, my, "#FFD700", 15); vur_t = 8; return

    if (gx, gy) in bloklar:
        vur_t = 10
        silinen = bloklar.pop((gx, gy))
        if silinen in ("kapi", "kapi_acik"): bloklar.pop((gx, gy-1), None)
        elif silinen in ("kapi_ust", "kapi_ust_acik"): bloklar.pop((gx, gy+1), None)
        elif silinen == "tnt":
            efekt(mx, my, "#FF4500", 22)
            for dx in range(-2, 3):
                for dy in range(-2, 3): bloklar.pop((gx+dx, gy+dy), None)
            for i, sx1, sy1, sx2, sy2 in list(ms.simgeler):
                if math.hypot((sx1+sx2)/2-mx, (sy1+sy2)/2-my) < 110: ms.kir(i)
            ms.tara()
        else: efekt(mx, my, "#888")
        return
    for i, sx1, sy1, sx2, sy2 in list(ms.simgeler):
        if sx1-5<=mx<=sx2+5 and sy1-5<=my<=sy2+5:
            vur_t = 10; ms.kir(i); ms.tara(); efekt(mx, my, "#4EE2EC"); return

    if not sag and hotbar[slot] != "el":
        if 0<=gx<VW//BLOK and 0<=gy<VH//BLOK:
            bx1, bx2, by1, by2 = gx*BLOK, (gx+1)*BLOK, gy*BLOK, (gy+1)*BLOK
            if not (x+9>bx1 and x-9<bx2 and y+38>by1 and y-26<by2):
                if hotbar[slot] == "kapi":
                    if gy > 0 and (gx, gy-1) not in bloklar:
                        bloklar[(gx, gy)] = "kapi"; bloklar[(gx, gy-1)] = "kapi_ust"; vur_t = 8
                else: bloklar[(gx, gy)] = hotbar[slot]; vur_t = 8
    else: vur_t = 10

def dongu():
    global x, y, vx, vy, yerde, adim, nefes, yon, vur_t, env_acik, eb, sb, rgb, fb, imlec_tut, slot, kare, firlat_t, firlat_vx, firlat_vy
    try:
        if tus(0x1B): ms.geri_getir(); root.destroy(); return
        if tus(0x52): ms.geri_getir(); ms.tara()
        if tus(0x43): bloklar.clear()
        for i, vk in enumerate((0x31, 0x32, 0x33, 0x34)):
            if tus(vk): slot = i
        if tus(0x45):
            if not eb: env_acik = not env_acik; eb = True
        else: eb = False
        pt = wintypes.POINT(); u32.GetCursorPos(ctypes.byref(pt))
        mx, my = pt.x - VX, pt.y - VY
        if tus(0x46):
            if not fb:
                if imlec_tut: firlat(mx, my)
                elif math.hypot(mx - x, my - (y - 8)) < 110:
                    imlec_tut = True; yon = 1 if mx >= x else -1; efekt(mx, my, TUR, 4)
                fb = True
        else: fb = False

        if tus(0x01):
            if not sb:
                if imlec_tut: firlat(mx, my)
                else: tikla(mx, my, False)
                sb = True
        else: sb = False
        if tus(0x02) and not imlec_tut:
            if not rgb: tikla(mx, my, True); rgb = True
        else: rgb = False
        if vur_t > 0: vur_t -= 1

        vx = (-8 if (tus(0x41) or tus(0x25)) else 0) + (8 if (tus(0x44) or tus(0x27)) else 0)
        if vx != 0: yon = -1 if vx < 0 else 1
        x = max(20, min(VW-20, x+vx))
        for (gx, gy), t in bloklar.items():
            if t in ("kapi_acik", "kapi_ust_acik", "merdiven"): continue
            bx1, bx2, by1, by2 = gx*BLOK, (gx+1)*BLOK, gy*BLOK, (gy+1)*BLOK
            if y+36>by1 and y-25<by2 and x+9>bx1 and x-9<bx2: x = (bx1-9) if vx>0 else (bx2+9)
        merd = any(t=="merdiven" and gx*BLOK<=x<=(gx+1)*BLOK and gy*BLOK<=y+34<=(gy+1)*BLOK for (gx, gy), t in bloklar.items())
        if merd: vy = -6 if (tus(0x57) or tus(0x26)) else (6 if (tus(0x53) or tus(0x28)) else 0); yerde = False
        elif (tus(0x57) or tus(0x26) or tus(0x20)) and yerde: vy, yerde = -15, False
        else: vy = min(18, vy+0.85)
        y += vy; yerde = False; zm = zemin_al(x, y)
        if y+38 >= zm: y, vy, yerde = zm-38, 0, True
        for (gx, gy), t in bloklar.items():
            if t in ("kapi_acik", "kapi_ust_acik", "merdiven"): continue
            bx1, bx2, by1, by2 = gx*BLOK, (gx+1)*BLOK, gy*BLOK, (gy+1)*BLOK
            if x+8>bx1 and x-8<bx2 and y+38>by1 and y-26<by2:
                if vy>=0 and y+38-vy<=by1+10:
                    y = by1-38
                    if t == "balcik": vy, yerde = -21, False; efekt(x, by1, "#73C949", 6)
                    elif t == "yatak": vy, yerde = -14, False
                    else: vy, yerde = 0, True
                elif vy<0 and y-26-vy>=by2-10: y, vy = by2+26, 0

        if vy >= 0 and not (tus(0x53) or tus(0x28)):
            for z_idx, (px1, py1, px2, py2) in enumerate(ms.pencereler):
                if px1 <= x <= px2 and y + 38 >= py1 and y + 38 - vy <= py1 + 12:
                    kapali = any(ox1 <= x <= ox2 and oy1 < py1 < oy2 for ox1, oy1, ox2, oy2 in ms.pencereler[:z_idx])
                    if not kapali: y, vy, yerde = py1 - 38, 0, True; break

        if vy >= 0 and not (tus(0x53) or tus(0x28)):
            simge_kapali = any(ox1 <= x <= ox2 and oy1 <= y + 38 <= oy2 for ox1, oy1, ox2, oy2 in ms.pencereler)
            if not simge_kapali:
                for i, sx1, sy1, sx2, sy2 in ms.simgeler:
                    if sx1<=x<=sx2 and y+38>=sy1 and y+38-vy<=sy1+10: y, vy, yerde = sy1-38, 0, True

        if imlec_tut:
            u32.SetCursorPos(int(x + 22 * yon + VX), int(y - 10 + VY))
        elif firlat_t > 0:
            firlat_t -= 1; firlat_vx *= 0.88; firlat_vy += 0.9
            nx, ny = max(5, min(VW - 5, mx + firlat_vx)), max(5, min(VH - 5, my + firlat_vy))
            u32.SetCursorPos(int(VX + nx), int(VY + ny))

        if vx!=0 and yerde: adim += 0.36
        else: adim, nefes = 0, nefes+0.08
        if kare % 15 == 0: ms.pencereleri_tara(wh)
        kare += 1
        ciz()
    except Exception: pass
    root.after(16, dongu)

dongu(); root.mainloop()
