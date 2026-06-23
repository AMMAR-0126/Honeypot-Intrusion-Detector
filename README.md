# 🛡️ DEFCON-MAIL — Automated Honeypot Framework v2.0

![Python](https://img.shields.io/badge/Python-3.x-blue?style=flat-square&logo=python)
![Platform](https://img.shields.io/badge/Platform-Kali%20Linux-557C94?style=flat-square&logo=linux)
![GUI](https://img.shields.io/badge/GUI-Tkinter-orange?style=flat-square)
![Version](https://img.shields.io/badge/Version-2.0-red?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Stars](https://img.shields.io/github/stars/AMMAR-0126/DEFCON-MAIL?style=social)

> **DEFCON-MAIL** is a GUI-based automated honeypot framework that simulates vulnerable services to detect, log, and alert on unauthorized intrusion attempts in real time.

**Author:** M Ammar Ansari | **Company:** Digital Forensics | **Version:** 2.0

---

## ✨ Features

- 🪤 **Multi-Service Honeypot** — Fake SSH, HTTP, and FTP services running simultaneously
- 📡 **Real-Time Intrusion Detection** — Instantly detects and logs all connection attempts
- 📍 **IP Geolocation** — Identifies attacker country, city, and ISP via ip-api.com
- 📧 **Email Alerts** — Instant Gmail notifications for every intrusion detected
- 📝 **File Logging** — All events saved to `honeypot_activity.log`
- 📊 **Live Dashboard** — Real-time GUI with intrusion counter, port monitor & event feed
- ⏱️ **Session Timer** — Live clock and attack rate (attacks per minute)

---

## 🪤 Honeypot Services

| Service | Port | Fake Banner |
|---------|------|-------------|
| SSH | 22 | `SSH-2.0-OpenSSH_8.4p1 Debian-5+deb11u1` |
| HTTP | 80 | Fake "VIP Admin Login Portal" page |
| FTP | 21 | `220 ProFTPD 1.3.5 Server (Debian) ready.` |

Each service captures the attacker's IP, payload, and geolocation data before closing the connection.

---

## 📊 Dashboard Overview

| Panel | Description |
|-------|-------------|
| ENGINE STATUS | Online/Offline indicator with pulsing dot |
| INTRUSIONS DETECTED | Live counter of total intrusion attempts |
| PORT MONITOR | Real-time status of SSH / HTTP / FTP listeners |
| LOG FILE | Path and size of the activity log file |
| EVENT FEED | Color-coded live stream of all intrusion events |

---

## 🔔 Email Alert Format

Every intrusion triggers an instant email alert:

```
CRITICAL HONEYPOT ALERT

Timestamp : 2025-01-01 12:00:00
Service   : SSH (Port 22)
Attacker  : 185.220.101.5
Location  : Moscow, Russia (RU)
ISP       : Tor Exit Node
Payload   : SSH-2.0-PuTTY_Release_0.79
```

---

## 🛠️ Requirements

### System
```bash
sudo apt install python3 python3-pip python3-tk
```

### Python Libraries
```bash
pip install requests
```

---

## ⚙️ Configuration

Before running, edit the email settings at the top of `honeypot.py`:

```python
SENDER_EMAIL       = "your_email@gmail.com"
RECEIVER_EMAIL     = "your_email@gmail.com"
GMAIL_APP_PASSWORD = "your_app_password_here"
```

### How to Get Gmail App Password:
1. Go to **Google Account → Security**
2. Enable **2-Step Verification**
3. Go to **App Passwords**
4. Generate a password for "Mail"
5. Paste it in `GMAIL_APP_PASSWORD`

---

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/AMMAR-0126/DEFCON-MAIL.git

# Navigate into the folder
cd DEFCON-MAIL

# Install dependencies
pip install requests

# Run the tool (root required for ports 21, 22, 80)
sudo python3 honeypot.py
```

---

## 🚀 Usage

```bash
sudo python3 honeypot.py
```

1. Tool launch hoga with the **DEFCON-MAIL** dashboard
2. Click **START ENGINE** to activate all honeypot services
3. SSH (22), HTTP (80), and FTP (21) listeners go **ONLINE**
4. Any connection attempt triggers:
   - Live event in the GUI feed
   - Entry in `honeypot_activity.log`
   - Email alert to your configured address
5. Click **STOP ENGINE** to shut down all listeners

> ⚠️ **Root/sudo required** to bind to ports 21, 22, and 80

---

## 📁 Project Structure

```
DEFCON-MAIL/
├── honeypot.py              # Main application
├── README.md                # Documentation
└── honeypot_activity.log    # Auto-created activity log
```

---

## 🎨 Event Color Coding

| Color | Event Type |
|-------|-----------|
| 🔵 Cyan | System messages & startup |
| 🟢 Green | SSH intrusion events |
| 🟠 Amber | HTTP intrusion events |
| 🔴 Red | FTP intrusion events & alerts |
| 🟣 Purple | Payload data |

---

## ⚠️ Disclaimer

> This tool is intended for **educational purposes** and **authorized network security monitoring only.**
> Deploy this honeypot **only on systems and networks you own or have explicit permission to monitor.**
> The developer is **not responsible** for any misuse or damage caused by this tool.
> Always comply with your local laws and ethical guidelines.

---

## 👨‍💻 Author

**M Ammar Ansari** — Digital Forensics
- 🐙 GitHub: [@AMMAR-0126](https://github.com/AMMAR-0126)

---

## 📄 License

This project is licensed under the **MIT License** — free to use, modify, and distribute.

---

<div align="center">
⭐ <b>If you found this useful, please give it a star!</b> ⭐
</div>
