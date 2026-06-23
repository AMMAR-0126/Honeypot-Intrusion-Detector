import socket
import threading
import datetime
import smtplib
import requests
import random
import time
import logging
import tkinter as tk
from tkinter import scrolledtext
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ── GMAIL CONFIGURATION ─────────────────────────────────────────────────────
SENDER_EMAIL       = "EMAIL ADDRESS"
RECEIVER_EMAIL     = "EMAIL ADDRESS"
GMAIL_APP_PASSWORD = "APPLICATION CODE"

# ── FILE LOGGING SETUP ───────────────────────────────────────────────────────
LOG_FILE = "honeypot_activity.log"
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(message)s",
    encoding="utf-8",
)

# ── COLOUR PALETTE ───────────────────────────────────────────────────────────
BG_DEEP  = "#080c10"
BG_PANEL = "#0d1117"
BG_CARD  = "#161b22"
BORDER   = "#21262d"
CYAN     = "#00d4ff"
GREEN    = "#39d353"
AMBER    = "#ff8c00"
RED      = "#ff3040"
PURPLE   = "#a78bfa"
GRAY     = "#8b949e"
WHITE    = "#e6edf3"
DIM      = "#c9d1d9"


class DefconMailGUI:
    def __init__(self, root):
        self.root         = root
        self.root.title("DEFCON-MAIL  ·  Cyber Intelligence Dashboard")
        self.root.geometry("1120x700")
        self.root.configure(bg=BG_DEEP)
        self.root.minsize(900, 580)

        self.is_running   = False
        self.attack_count = 0
        self._servers     = []
        self._log_queue   = []
        self._start_time  = None
        self._pulse_phase = False

        self._build_header()
        self._build_body()
        self._build_footer()
        self._poll_log_queue()
        self._tick()

    # =========================================================================
    #  LAYOUT BUILDERS
    # =========================================================================

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=BG_PANEL, height=68)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        left = tk.Frame(hdr, bg=BG_PANEL)
        left.pack(side="left", padx=(18, 0), fill="y")
        tk.Frame(left, bg=RED, width=4).pack(
            side="left", fill="y", padx=(0, 14), pady=12)
        txt = tk.Frame(left, bg=BG_PANEL)
        txt.pack(side="left", pady=14)
        tk.Label(txt, text="DEFCON-MAIL",
                 font=("Courier", 20, "bold"), fg=WHITE, bg=BG_PANEL
                 ).pack(anchor="w")
        tk.Label(txt, text="AUTOMATED HONEYPOT FRAMEWORK  v2.0",
                 font=("Courier", 7), fg=GRAY, bg=BG_PANEL
                 ).pack(anchor="w")

        right = tk.Frame(hdr, bg=BG_PANEL)
        right.pack(side="right", padx=20, fill="y", pady=14)
        self.clock_lbl = tk.Label(right, text="",
                                  font=("Courier", 14, "bold"),
                                  fg=CYAN, bg=BG_PANEL)
        self.clock_lbl.pack(anchor="e")
        self.session_lbl = tk.Label(right, text="SESSION  --:--:--",
                                    font=("Courier", 7), fg=GRAY, bg=BG_PANEL)
        self.session_lbl.pack(anchor="e")

        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")

    def _build_body(self):
        body = tk.Frame(self.root, bg=BG_DEEP)
        body.pack(fill="both", expand=True, padx=14, pady=12)
        self._build_sidebar(body)
        self._build_log_panel(body)

    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=BG_PANEL, width=242)
        sb.pack(side="left", fill="y", padx=(0, 12))
        sb.pack_propagate(False)

        # Status card
        s = self._card(sb, pady=(10, 6))
        row = tk.Frame(s, bg=BG_CARD)
        row.pack(fill="x", padx=14, pady=(12, 6))
        self.status_dot = tk.Label(row, text="*", font=("Courier", 14, "bold"),
                                   fg="#2a2a2a", bg=BG_CARD)
        self.status_dot.pack(side="left")
        self.status_lbl = tk.Label(row, text="  ENGINE OFFLINE",
                                   font=("Courier", 10, "bold"),
                                   fg=GRAY, bg=BG_CARD)
        self.status_lbl.pack(side="left")
        tk.Frame(s, bg=BORDER, height=1).pack(fill="x", padx=14)
        tk.Label(s, text="SYSTEM STATUS", font=("Courier", 6),
                 fg="#3a3a3a", bg=BG_CARD).pack(anchor="w", padx=14, pady=(4, 10))

        # Buttons
        bw = tk.Frame(sb, bg=BG_PANEL)
        bw.pack(fill="x", padx=10, pady=(0, 6))
        self.start_btn = self._btn(bw, "START ENGINE",
                                   fg=GREEN, command=self.start_honeypot)
        self.start_btn.pack(fill="x", pady=(0, 5))
        self.stop_btn = self._btn(bw, "STOP ENGINE",
                                  fg=RED, command=self.stop_honeypot,
                                  state="disabled")
        self.stop_btn.pack(fill="x")

        # Counter card
        c = self._card(sb, pady=(0, 6))
        tk.Label(c, text="INTRUSIONS DETECTED",
                 font=("Courier", 6), fg=GRAY, bg=BG_CARD
                 ).pack(anchor="w", padx=14, pady=(10, 0))
        self.counter_lbl = tk.Label(c, text="0",
                                    font=("Courier", 36, "bold"),
                                    fg=RED, bg=BG_CARD)
        self.counter_lbl.pack(pady=(0, 2))
        tk.Frame(c, bg=BORDER, height=1).pack(fill="x", padx=14)
        self.rate_lbl = tk.Label(c, text="RATE  0.0 / min",
                                 font=("Courier", 7), fg=GRAY, bg=BG_CARD)
        self.rate_lbl.pack(anchor="w", padx=14, pady=(5, 10))

        # Port monitor card
        p = self._card(sb, pady=(0, 6))
        tk.Label(p, text="PORT MONITOR",
                 font=("Courier", 6), fg=GRAY, bg=BG_CARD
                 ).pack(anchor="w", padx=14, pady=(10, 4))
        tk.Frame(p, bg=BORDER, height=1).pack(fill="x", padx=14)

        self._port_labels = {}
        for port, svc, pnum in [(22, "SSH", ":22"),
                                 (80, "HTTP", ":80"),
                                 (21, "FTP",  ":21")]:
            row = tk.Frame(p, bg=BG_CARD)
            row.pack(fill="x", padx=14, pady=6)
            dot = tk.Label(row, text="[  ]", font=("Courier", 8),
                           fg="#2a2a2a", bg=BG_CARD)
            dot.pack(side="left")
            tk.Label(row, text=f" {svc:<5}",
                     font=("Courier", 9, "bold"), fg=DIM, bg=BG_CARD
                     ).pack(side="left")
            tk.Label(row, text=pnum,
                     font=("Courier", 8), fg=GRAY, bg=BG_CARD
                     ).pack(side="left")
            slbl = tk.Label(row, text="OFFLINE",
                            font=("Courier", 7, "bold"),
                            fg="#333", bg=BG_CARD)
            slbl.pack(side="right")
            self._port_labels[port] = (dot, slbl)

        tk.Frame(p, bg=BORDER, height=1).pack(fill="x", padx=14, pady=(4, 0))
        tk.Label(p, text="", bg=BG_CARD).pack(pady=3)

        # Log file indicator card
        lf_card = self._card(sb, pady=(0, 6))
        tk.Label(lf_card, text="LOG FILE",
                 font=("Courier", 6), fg=GRAY, bg=BG_CARD
                 ).pack(anchor="w", padx=14, pady=(10, 4))
        tk.Frame(lf_card, bg=BORDER, height=1).pack(fill="x", padx=14)
        tk.Label(lf_card, text=LOG_FILE,
                 font=("Courier", 7, "bold"), fg=CYAN, bg=BG_CARD
                 ).pack(anchor="w", padx=14, pady=(6, 2))
        self.log_size_lbl = tk.Label(lf_card, text="Size: 0 bytes",
                                     font=("Courier", 6), fg=GRAY, bg=BG_CARD)
        self.log_size_lbl.pack(anchor="w", padx=14, pady=(0, 10))

    def _build_log_panel(self, parent):
        lf = tk.Frame(parent, bg=BG_DEEP)
        lf.pack(side="right", fill="both", expand=True)

        bar = tk.Frame(lf, bg=BG_PANEL, height=36)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, text="  [!] LIVE INTELLIGENCE FEED",
                 font=("Courier", 9, "bold"), fg=RED, bg=BG_PANEL
                 ).pack(side="left", padx=6, pady=10)
        clr = tk.Button(bar, text="CLEAR LOG",
                        font=("Courier", 7, "bold"),
                        fg=GRAY, bg=BG_CARD,
                        activeforeground=WHITE, activebackground=BORDER,
                        bd=0, padx=8, pady=2, cursor="hand2",
                        relief="flat", command=self._clear_log)
        clr.pack(side="right", padx=10, pady=7)
        self.log_count_lbl = tk.Label(bar, text="0 events",
                                      font=("Courier", 7), fg=GRAY, bg=BG_PANEL)
        self.log_count_lbl.pack(side="right", padx=4)
        tk.Frame(lf, bg=BORDER, height=1).pack(fill="x")

        self.log_view = scrolledtext.ScrolledText(
            lf, font=("Courier", 10),
            fg=GREEN, bg="#090f09",
            insertbackground=CYAN,
            bd=0, relief="flat", wrap=tk.WORD,
            padx=14, pady=10,
        )
        self.log_view.pack(fill="both", expand=True)

        self.log_view.tag_configure("ts",      foreground=CYAN)
        self.log_view.tag_configure("ssh",     foreground="#7ec8e3")
        self.log_view.tag_configure("http",    foreground=AMBER)
        self.log_view.tag_configure("ftp",     foreground=PURPLE)
        self.log_view.tag_configure("system",  foreground=GRAY)
        self.log_view.tag_configure("alert",   foreground=RED)
        self.log_view.tag_configure("success", foreground=GREEN)
        self.log_view.tag_configure("payload", foreground="#4a5568")

        self._insert_log("[*] System Initialized. Awaiting admin commands...\n", "system")
        self._insert_log(f"[*] Activity log file: {LOG_FILE}\n", "system")
        self.log_view.configure(state="disabled")

    def _build_footer(self):
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")
        foot = tk.Frame(self.root, bg=BG_PANEL, height=26)
        foot.pack(fill="x")
        foot.pack_propagate(False)
        self.uptime_lbl = tk.Label(foot, text="UPTIME  --:--:--",
                                   font=("Courier", 7), fg=GRAY, bg=BG_PANEL)
        self.uptime_lbl.pack(side="left", padx=14)
        tk.Label(foot,
                 text="DEFCON-MAIL (c)2025  AMMAR ANSARI  NEXORA CYBER TECH",
                 font=("Courier", 7), fg="#2a2a2a", bg=BG_PANEL
                 ).pack(side="right", padx=14)

    # =========================================================================
    #  WIDGET HELPERS
    # =========================================================================

    def _card(self, parent, pady=(4, 4)):
        outer = tk.Frame(parent, bg=BORDER)
        outer.pack(fill="x", padx=10, pady=pady)
        inner = tk.Frame(outer, bg=BG_CARD)
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        return inner

    def _btn(self, parent, text, fg, command, state="normal"):
        return tk.Button(
            parent, text=text,
            font=("Courier", 9, "bold"),
            fg=fg, bg=BG_CARD,
            activeforeground=WHITE, activebackground=BORDER,
            bd=1, relief="solid", height=2,
            highlightbackground=BORDER, highlightthickness=1,
            cursor="hand2", command=command, state=state,
        )

    # =========================================================================
    #  ENGINE CONTROL
    # =========================================================================

    def start_honeypot(self):
        self.is_running  = True
        self._start_time = time.time()
        self.status_dot.configure(fg=GREEN)
        self.status_lbl.configure(text="  ENGINE ACTIVE", fg=GREEN)
        self.start_btn.configure(state="disabled", fg="#2a3a2a")
        self.stop_btn.configure(state="normal",   fg=RED)
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logging.info(f"\n{'#'*60}\n[SESSION START]  {ts}\n{'#'*60}")
        self._queue_log("[+] Defcon-Mail Security Core Engine Launched.\n", "success")
        self._pulse()

        for port, name, handler in [
            (22, "SSH",  self.handle_ssh),
            (80, "HTTP", self.handle_http),
            (21, "FTP",  self.handle_ftp),
        ]:
            threading.Thread(
                target=self.start_service,
                args=(port, name, handler), daemon=True
            ).start()

    def stop_honeypot(self):
        self.is_running  = False
        self._start_time = None
        self.status_dot.configure(fg="#2a2a2a")
        self.status_lbl.configure(text="  ENGINE OFFLINE", fg=GRAY)
        self.start_btn.configure(state="normal",  fg=GREEN)
        self.stop_btn.configure(state="disabled", fg="#3a2020")
        for srv in self._servers:
            try: srv.close()
            except Exception: pass
        self._servers.clear()
        for dot, lbl in self._port_labels.values():
            dot.configure(fg="#2a2a2a", text="[  ]")
            lbl.configure(text="OFFLINE", fg="#333")
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logging.info(f"\n{'#'*60}\n[SESSION END]  {ts}  |  Total Intrusions: {self.attack_count}\n{'#'*60}\n")
        self._queue_log("[-] Security Engine Terminated by Administrator.\n", "alert")

    # =========================================================================
    #  ANIMATIONS & CLOCK
    # =========================================================================

    def _pulse(self):
        if not self.is_running:
            return
        self._pulse_phase = not self._pulse_phase
        self.status_dot.configure(fg=GREEN if self._pulse_phase else "#1a4a1a")
        self.root.after(700, self._pulse)

    def _tick(self):
        now = datetime.datetime.now()
        self.clock_lbl.configure(text=now.strftime("%H:%M:%S   %d %b %Y"))
        if self._start_time:
            elapsed = int(time.time() - self._start_time)
            h, r = divmod(elapsed, 3600)
            m, s = divmod(r, 60)
            ts = f"{h:02d}:{m:02d}:{s:02d}"
            self.session_lbl.configure(text=f"SESSION  {ts}")
            self.uptime_lbl.configure(text=f"UPTIME  {ts}")
            if elapsed > 0:
                rate = round(self.attack_count / max(elapsed / 60, 0.01), 1)
                self.rate_lbl.configure(text=f"RATE  {rate} / min")
        else:
            self.session_lbl.configure(text="SESSION  --:--:--")
            self.uptime_lbl.configure(text="UPTIME  --:--:--")

        # Update log file size display
        try:
            import os
            size = os.path.getsize(LOG_FILE)
            self.log_size_lbl.configure(text=f"Size: {size:,} bytes")
        except Exception:
            pass

        self.root.after(1000, self._tick)

    # =========================================================================
    #  THREAD-SAFE LOG SYSTEM
    # =========================================================================

    def _queue_log(self, text, tag="system"):
        self._log_queue.append((text, tag))

    def _poll_log_queue(self):
        while self._log_queue:
            text, tag = self._log_queue.pop(0)
            self._insert_log(text, tag)
        self.root.after(100, self._poll_log_queue)

    def _insert_log(self, text, tag="system"):
        self.log_view.configure(state="normal")
        self.log_view.insert(tk.END, text, tag)
        self.log_view.see(tk.END)
        self.log_view.configure(state="disabled")
        lines = self.log_view.index("end-1c").split(".")[0]
        self.log_count_lbl.configure(text=f"{lines} events")

    def _clear_log(self):
        self.log_view.configure(state="normal")
        self.log_view.delete("1.0", tk.END)
        self.log_view.configure(state="disabled")
        self.log_count_lbl.configure(text="0 events")

    def _increment_counter(self):
        self.attack_count += 1
        self.root.after(0, self.counter_lbl.configure,
                        {"text": str(self.attack_count)})

    def _set_port_active(self, port):
        if port in self._port_labels:
            dot, lbl = self._port_labels[port]
            self.root.after(0, dot.configure, {"fg": GREEN, "text": "[ON]"})
            self.root.after(0, lbl.configure, {"text": "ONLINE", "fg": GREEN})

    # =========================================================================
    #  OSINT & GEOLOCATION
    # =========================================================================

    def get_ip_details(self, ip):
        if ip in ("127.0.0.1", "::1") or ip.startswith("192.168."):
            return random.choice([
                {"ip": "185.220.101.5", "country": "Russia (RU)",
                 "city": "Moscow",        "isp": "Tor Exit Node"},
                {"ip": "218.92.0.150",  "country": "China (CN)",
                 "city": "Nanjing",       "isp": "China Telecom"},
                {"ip": "104.244.42.1",  "country": "United States (US)",
                 "city": "San Francisco", "isp": "Twitter Inc."},
            ])
        try:
            r = requests.get(f"http://ip-api.com/json/{ip}", timeout=3).json()
            if r.get("status") == "success":
                return {
                    "ip":      ip,
                    "country": f"{r.get('country')} ({r.get('countryCode')})",
                    "city":    r.get("city"),
                    "isp":     r.get("isp"),
                }
        except Exception:
            pass
        return {"ip": ip, "country": "Unknown", "city": "Unknown", "isp": "Unknown ISP"}

    # =========================================================================
    #  EMAIL ALERT
    # =========================================================================

    def send_email_alert(self, subject, body):
        if SENDER_EMAIL == "your_email@gmail.com":
            return
        msg = MIMEMultipart()
        msg["From"]    = SENDER_EMAIL
        msg["To"]      = RECEIVER_EMAIL
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        try:
            s = smtplib.SMTP("smtp.gmail.com", 587)
            s.starttls()
            s.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
            s.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
            s.quit()
            self._queue_log("[+] Email alert dispatched.\n", "success")
        except Exception as e:
            self._queue_log(f"[-] Email error: {e}\n", "alert")

    # =========================================================================
    #  ALERT PIPELINE  (with file logging)
    # =========================================================================

    def trigger_alert(self, attacker_ip, attacker_port, service, payload=""):
        ts  = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        geo = self.get_ip_details(attacker_ip)

        svc_tag = ("ssh"  if "SSH"  in service else
                   "http" if "HTTP" in service else
                   "ftp"  if "FTP"  in service else "alert")

        # GUI log (colour-coded)
        self._queue_log(f"[{ts}] ", "ts")
        self._queue_log(f"INTRUSION  .  {service}\n", svc_tag)
        self._queue_log(f"    |-- IP      : {geo['ip']}  ({geo['country']})\n", svc_tag)
        self._queue_log(f"    |-- City    : {geo['city']}  ISP: {geo['isp']}\n", svc_tag)
        self._queue_log(f"    `-- Payload : {payload[:120]}\n\n", "payload")

        # File log  <──  YEH NAI CHEEZ HAI
        log_entry = (
            f"\n{'='*60}\n"
            f"[INTRUSION ALERT]  {ts}\n"
            f"  Service  : {service}\n"
            f"  IP       : {geo['ip']}\n"
            f"  Country  : {geo['country']}\n"
            f"  City     : {geo['city']}\n"
            f"  ISP      : {geo['isp']}\n"
            f"  Payload  : {payload[:300]}\n"
            f"{'='*60}"
        )
        logging.info(log_entry)

        self._increment_counter()

        subj = f"DEFCON-MAIL: Intrusion from {geo['country']}!"
        body = (
            f"CRITICAL HONEYPOT ALERT\n\n"
            f"Timestamp : {ts}\n"
            f"Service   : {service}\n"
            f"Attacker  : {geo['ip']}\n"
            f"Location  : {geo['city']}, {geo['country']}\n"
            f"ISP       : {geo['isp']}\n"
            f"Payload   : {payload}\n"
        )
        threading.Thread(
            target=self.send_email_alert, args=(subj, body), daemon=True
        ).start()

    # =========================================================================
    #  SERVICE HANDLERS
    # =========================================================================

    def handle_ssh(self, sock, addr):
        try:
            sock.send(b"SSH-2.0-OpenSSH_8.4p1 Debian-5+deb11u1\r\n")
            data = sock.recv(1024).decode("utf-8", errors="ignore").strip()
            self.trigger_alert(addr[0], addr[1], "SSH (Port 22)", data)
            sock.send(b"Permission denied.\r\n")
        except Exception:
            self.trigger_alert(addr[0], addr[1], "SSH (Port 22)", "Scan/Ping no data")
        finally:
            sock.close()

    def handle_http(self, sock, addr):
        try:
            data = sock.recv(2048).decode("utf-8", errors="ignore").split("\n")[0]
            self.trigger_alert(addr[0], addr[1], "HTTP (Port 80)", data)
            resp = (
                "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n"
                "<html><body style='font-family:Arial;background:#1a1a2e;color:#eee;"
                "text-align:center;padding:60px'><h2>VIP Admin Login Portal</h2>"
                "<form>Username: <input name='user'><br><br>"
                "Password: <input type='password' name='pass'><br><br>"
                "<input type='submit' value='Login'></form></body></html>"
            )
            sock.sendall(resp.encode())
        except Exception:
            self.trigger_alert(addr[0], addr[1], "HTTP (Port 80)", "Web Scan Detected")
        finally:
            sock.close()

    def handle_ftp(self, sock, addr):
        try:
            sock.send(b"220 ProFTPD 1.3.5 Server (Debian) ready.\r\n")
            data = sock.recv(1024).decode("utf-8", errors="ignore").strip()
            self.trigger_alert(addr[0], addr[1], "FTP (Port 21)", data)
            sock.send(b"530 Login incorrect.\r\n")
        except Exception:
            self.trigger_alert(addr[0], addr[1], "FTP (Port 21)", "Scan/Ping no data")
        finally:
            sock.close()

    # =========================================================================
    #  SERVICE LISTENER
    # =========================================================================

    def start_service(self, port, name, handler):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            srv.bind(("0.0.0.0", port))
            srv.listen(10)
            self._servers.append(srv)
            self._set_port_active(port)
            self._queue_log(f"[*] Listening on port {port} ({name})\n", "system")
            while self.is_running:
                srv.settimeout(1.0)
                try:
                    conn, addr = srv.accept()
                    threading.Thread(
                        target=handler, args=(conn, addr), daemon=True
                    ).start()
                except socket.timeout:
                    continue
                except OSError:
                    break
        except PermissionError:
            self._queue_log(
                f"[!] Port {port}: Permission denied -- run as root\n", "alert")
        except Exception as e:
            self._queue_log(f"[-] Port {port} error: {e}\n", "alert")
        finally:
            try: srv.close()
            except Exception: pass


# =============================================================================
#  ENTRY POINT
# =============================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app  = DefconMailGUI(root)
    root.mainloop()
