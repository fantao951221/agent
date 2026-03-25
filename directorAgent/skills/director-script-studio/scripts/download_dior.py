import subprocess, os, sys

os.chdir(r"C:\Users\Administrator\.openclaw\workspace\skills\director-script-studio")
sys.stdout.reconfigure(encoding='utf-8')

output_dir = r"C:\Users\Administrator\.openclaw\workspace\skills\director-script-studio\videos"
os.makedirs(output_dir, exist_ok=True)

urls = [
    ("1", "https://v77.tiktokcdn-eu.com/921b00d982e218f8c57e84432c304955/69c4a95c/video/tos/maliva/tos-maliva-ve-0068c799-us/oMN2I0vsGYMiCFATBAE7C5pfOFIwIiIBPSpAlw/?a=1233&bti=OTg7QGo5QHM6OjZALTAzYCMvcCMxNDNg&ch=0&cr=13&dr=0&er=0&lr=all&net=0&cd=0%7C0%7C0%7C&cv=1&br=1812&bt=906&cs=0&ds=6&ft=XsFbEqq3mbuPD1280Wms3wUYAdJ5aeF~O5&mime_type=video_mp4&qs=0&rc=Z2YzZGc5Mzs7NGc2O2hkaUBpajVvNnM5cjo0MzMzZzczNEAyYjVeMjFeNTIxMC8zYmAzYSNmMS1qMmRjNm9hLS1kMS9zcw%3D%3D&vvpl=1&l=2026032503344301505DC6BFD2AD05E799&btag=e000b0000"),
    ("3", "https://v15m-perf.tiktokcdn-eu.com/b20e7648305e38027f347ca3957ff2b8/69c4a993/video/tos/maliva/tos-maliva-ve-0068c799-us/oIAxAibMviNJrCDQI0iB0nfVEVW9A48Biqgs2I/?a=1233&bti=OTg7QGo5QHM6OjZALTAzYCMvcCMxNDNg&ch=0&cr=13&dr=0&er=0&lr=all&net=0&cd=0%7C0%7C0%7C&cv=1&br=2502&bt=1251&cs=0&ds=6&ft=e__XKgm.MPinSNvjV42MD~zfu152erIkaYlc&mime_type=video_mp4&qs=0&rc=NjZoaDpmODM4OjM3Ojo2OkBpanVtam45cnA6NDMzaTczNEBgYGJiNTMwNWAxM2MxXjYtYSNeYGNpMmRjbGRhLS1kMTJzcw%3D%3D&vvpl=1&l=202603250334461D389031057DFB062D10&btag=e00090000"),
]

for idx, url in urls:
    out_file = os.path.join(output_dir, f"video_{idx}.mp4")
    print(f"Downloading video {idx}...")
    cmd = [
        'yt-dlp',
        '-f', 'bestvideo+bestaudio/best',
        '--no-playlist',
        '-o', out_file,
        url
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if os.path.exists(out_file):
        size = os.path.getsize(out_file) / 1024 / 1024
        print(f"  -> Saved: {out_file} ({size:.1f} MB)")
    else:
        print(f"  -> FAILED: {result.stdout[-300:]}{result.stderr[-300:]}")
